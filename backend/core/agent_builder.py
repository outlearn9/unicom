from typing import Dict, Any, List, Optional, Union
from pydantic import BaseModel, Field
from datetime import datetime
import json
import uuid
from .ai.llm_manager import AIService
from .ai.user_behavior import PersonaManager
from .browser.headless import HeadlessBrowserManager, BrowserAction

class AgentStep(BaseModel):
    """Individual step in an agent's workflow"""
    step_id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    description: str
    action_type: str  # "browser", "api", "ai", "condition", "loop"
    parameters: Dict[str, Any] = Field(default_factory=dict)
    next_step: Optional[str] = None
    error_step: Optional[str] = None

class AgentWorkflow(BaseModel):
    """Complete workflow for an agent"""
    workflow_id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    name: str
    description: str
    created_at: datetime = Field(default_factory=datetime.now)
    updated_at: datetime = Field(default_factory=datetime.now)
    steps: Dict[str, AgentStep]
    first_step: str
    variables: Dict[str, Any] = Field(default_factory=dict)
    user_id: str

from .ai.negotiation import NegotiationService, NegotiationStrategy, NegotiationProposal
from .ai.supervisor import SupervisorService, DecisionCriteria

class AgentBuilder:
    def __init__(self, service_registry=None):
        self.service_registry = service_registry
        self.ai_service = None
        self.browser_manager = None
        self.negotiation_service = NegotiationService()
        self.supervisor_service = SupervisorService()
        
        # Register default decision criteria
        self._register_default_criteria()
        
    async def initialize(self):
        """Initialize the agent builder and its services"""
        await self.service_registry.initialize()
        
    async def close(self):
        """Cleanup resources"""
        await self.service_registry.close()
        
    async def create_workflow_from_description(
        self, description: str, user_id: str
    ) -> AgentWorkflow:
        """Create a workflow from natural language description"""
        # Use AI to break down the task into steps
        workflow_plan = await self.ai_service.generate_workflow(
            prompt=f"""
            Create a workflow for the following task: {description}
            Break it down into simple steps using these action types:
            - browser: For web interactions
            - api: For API calls
            - ai: For AI processing
            - condition: For decision making
            - loop: For repetitive tasks
            
            Focus on safety and reliability.
            """
        )
        
        # Convert the plan into actual workflow steps
        steps = {}
        first_step = None
        current_step = None
        
        for step in workflow_plan["steps"]:
            step_id = str(uuid.uuid4())
            if not first_step:
                first_step = step_id
                
            steps[step_id] = AgentStep(
                step_id=step_id,
                description=step["description"],
                action_type=step["type"],
                parameters=step.get("parameters", {}),
                next_step=None,
                error_step=None
            )
            
            if current_step:
                steps[current_step].next_step = step_id
            current_step = step_id
        
        return AgentWorkflow(
            name=workflow_plan["name"],
            description=description,
            steps=steps,
            first_step=first_step,
            user_id=user_id
        )
    
    async def improve_workflow(
        self, workflow: AgentWorkflow, improvement: str
    ) -> AgentWorkflow:
        """Improve workflow based on user feedback"""
        improved_plan = await self.ai_service.improve_workflow(
            current_workflow=workflow.dict(),
            improvement=improvement
        )
        
        # Update workflow with improvements
        workflow.steps = {
            step_id: AgentStep(**step_data)
            for step_id, step_data in improved_plan["steps"].items()
        }
        workflow.updated_at = datetime.now()
        
        return workflow
    
    async def validate_workflow(self, workflow: AgentWorkflow) -> Dict[str, Any]:
        """Validate workflow for safety and completeness"""
        validation_result = {
            "is_valid": True,
            "warnings": [],
            "errors": []
        }
        
        # Check for basic safety issues
        for step_id, step in workflow.steps.items():
            # Validate browser actions
            if step.action_type == "browser":
                if "url" in step.parameters:
                    # Check for unsafe URLs
                    if not step.parameters["url"].startswith(("http://", "https://")):
                        validation_result["errors"].append(
                            f"Step {step_id}: Invalid URL protocol"
                        )
            
            # Validate API actions
            elif step.action_type == "api":
                if not step.parameters.get("endpoint"):
                    validation_result["errors"].append(
                        f"Step {step_id}: Missing API endpoint"
                    )
            
            # Check for infinite loops
            elif step.action_type == "loop":
                if "max_iterations" not in step.parameters:
                    validation_result["warnings"].append(
                        f"Step {step_id}: Loop without maximum iterations limit"
                    )
        
        # Check workflow completeness
        visited_steps = set()
        current_step = workflow.first_step
        
        while current_step:
            if current_step in visited_steps:
                validation_result["errors"].append("Workflow contains a cycle")
                break
                
            visited_steps.add(current_step)
            current_step = workflow.steps[current_step].next_step
        
        unvisited_steps = set(workflow.steps.keys()) - visited_steps
        if unvisited_steps:
            validation_result["errors"].append(
                f"Unreachable steps: {', '.join(unvisited_steps)}"
            )
        
        validation_result["is_valid"] = not validation_result["errors"]
        return validation_result
    
    async def execute_workflow(
        self, workflow: AgentWorkflow, context: Dict[str, Any] = None
    ) -> Dict[str, Any]:
        """Execute a workflow"""
        context = context or {}
        
        # Enrich context with user data from all services
        user_context = self.service_registry.get_user_context(workflow.user_id)
        context.update(user_context)
        
        # Track workflow execution
        await self.service_registry.persona_manager.track_interaction(
            user_id=workflow.user_id,
            interaction_type="workflow_execution",
            feature=workflow.name,
            context={"workflow_id": workflow.workflow_id}
        )
        
        results = []
        current_step_id = workflow.first_step
        
        try:
            while current_step_id:
                step = workflow.steps[current_step_id]
                step_result = await self._execute_step(step, context)
                
                results.append({
                    "step_id": current_step_id,
                    "description": step.description,
                    "result": step_result
                })
                
                # Update context with step result
                context[f"step_{current_step_id}"] = step_result
                
                # Handle conditions
                if step.action_type == "condition":
                    current_step_id = (
                        step.next_step if step_result.get("condition_met")
                        else step.error_step
                    )
                else:
                    current_step_id = step.next_step
            
            return {
                "success": True,
                "results": results,
                "context": context
            }
            
        except Exception as e:
            return {
                "success": False,
                "error": str(e),
                "partial_results": results,
                "failed_step": current_step_id
            }
    
    async def _execute_step(
        self, step: AgentStep, context: Dict[str, Any]
    ) -> Dict[str, Any]:
        """Execute a single workflow step"""
        if step.action_type == "negotiate":
            return await self.handle_negotiation(
                proposal=NegotiationProposal(**step.parameters.get("proposal", {})),
                workflow=context.get("workflow"),
                strategy_params=step.parameters.get("strategy", {})
            )
        elif step.action_type == "browser":
            session_id = await self.browser_manager.create_session()
            try:
                actions = [BrowserAction(**action) for action in step.parameters["actions"]]
                results = await self.browser_manager.execute_actions(session_id, actions)
                return {"browser_results": results}
            finally:
                await self.browser_manager.close_session(session_id)
                
        elif step.action_type == "api":
            # Execute API call
            return await self.ai_service.execute_api_call(**step.parameters)
            
        elif step.action_type == "ai":
            # Execute AI task
            return await self.ai_service.generate_response(**step.parameters)
            
        elif step.action_type == "condition":
            # Evaluate condition
            condition_met = await self._evaluate_condition(step.parameters, context)
            return {"condition_met": condition_met}
            
        elif step.action_type == "loop":
            # Execute loop
            loop_results = []
            max_iterations = step.parameters.get("max_iterations", 10)
            
            for i in range(max_iterations):
                if not await self._evaluate_condition(
                    step.parameters.get("continue_condition", {}),
                    context
                ):
                    break
                    
                loop_result = await self._execute_step(
                    AgentStep(**step.parameters["loop_step"]),
                    context
                )
                loop_results.append(loop_result)
                
            return {"loop_results": loop_results}
            
        return {"error": f"Unknown action type: {step.action_type}"}
    
    def _register_default_criteria(self):
        """Register default decision criteria for the supervisor"""
        self.supervisor_service.register_decision_criteria(
            "consensus",
            DecisionCriteria(
                priority=1,
                weight=0.3,
                evaluation_logic="consensus",
                constraints={},
                required_consensus=0.7
            )
        )
        
        self.supervisor_service.register_decision_criteria(
            "optimization",
            DecisionCriteria(
                priority=2,
                weight=0.4,
                evaluation_logic="optimization",
                constraints={
                    "efficiency": {"min": 0.6, "target": 0.9},
                    "cost": {"max": 1000, "target": 500},
                    "time": {"max": 48, "target": 24}
                }
            )
        )
        
        self.supervisor_service.register_decision_criteria(
            "risk_assessment",
            DecisionCriteria(
                priority=3,
                weight=0.3,
                evaluation_logic="risk_assessment",
                constraints={
                    "risk_level": {"max": 0.7, "target": 0.3},
                    "uncertainty": {"max": 0.5, "target": 0.2}
                }
            )
        )
        
    async def supervise_negotiations(
        self,
        proposals: List[NegotiationProposal],
        context: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """
        Have the supervisor evaluate and make decisions on multiple negotiations
        """
        try:
            decision = await self.supervisor_service.oversee_negotiation(
                proposals=proposals,
                context=context or {}
            )
            
            result = {
                "success": True,
                "decision": decision.dict(),
                "action_required": decision.decision != "accept"
            }
            
            if decision.decision == "modify":
                # Create new negotiation with modified terms
                modified_proposal = await self.negotiation_service.initiate_negotiation(
                    proposer_id="supervisor",
                    receiver_id=decision.affected_agents[0],
                    objective="Modified proposal from supervisor",
                    terms=decision.modified_terms,
                    strategy=NegotiationStrategy(
                        strategy_type="balanced",
                        priority_weights={"efficiency": 0.4, "fairness": 0.6},
                        concession_rate=0.1,
                        max_rounds=3,
                        timeout=300,
                        fallback_options=[]
                    )
                )
                result["modified_proposal"] = modified_proposal.dict()
                
            return result
            
        except Exception as e:
            return {
                "success": False,
                "error": str(e)
            }
            
    async def _evaluate_condition(
        self, condition: Dict[str, Any], context: Dict[str, Any]
    ) -> bool:
        """Evaluate a condition using context variables"""
        try:
            if "ai_evaluation" in condition:
                # Use AI to evaluate complex conditions
                return await self.ai_service.evaluate_condition(
                    condition["ai_evaluation"],
                    context
                )
            
            # Simple condition evaluation
            variable = context.get(condition["variable"])
            operator = condition["operator"]
            value = condition["value"]
            
            if operator == "equals":
                return variable == value
            elif operator == "contains":
                return value in variable
            elif operator == "greater_than":
                return variable > value
            elif operator == "less_than":
                return variable < value
            
            return False
            
        except Exception:
            return False
