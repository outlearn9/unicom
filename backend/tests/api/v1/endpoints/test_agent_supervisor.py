from typing import Dict, Any
from datetime import datetime, timedelta
import pytest
from ....core.agent_builder import AgentBuilder
from ....core.ai.negotiation import NegotiationProposal, NegotiationStatus, NegotiationStrategy

class TestAgentSupervisor:
    @pytest.fixture
    async def setup(self):
        """Setup test environment"""
        self.agent_builder = AgentBuilder()
        yield
        
    async def test_supervisor_multi_agent_negotiation(self):
        """Test supervisor managing negotiations between multiple agents"""
        # Create multiple agent workflows
        agents = {}
        agent_descriptions = {
            "scheduler": "Schedule meetings and manage calendar",
            "resource_manager": "Manage and allocate resources",
            "budget_manager": "Handle budget and expenses",
            "task_manager": "Manage tasks and deadlines"
        }
        
        for role, description in agent_descriptions.items():
            agents[role] = await self.agent_builder.create_workflow_from_description(
                description=description,
                user_id="test_user"
            )
            
        # Create multiple negotiations
        negotiations = []
        
        # Negotiation 1: Schedule a team meeting
        meeting_terms = {
            "duration": 60,
            "time": datetime.now() + timedelta(days=1),
            "participants": ["user1", "user2", "user3"],
            "resources_needed": ["meeting_room", "projector"]
        }
        
        meeting_proposal = await self.agent_builder.initiate_negotiation(
            proposer_workflow=agents["scheduler"],
            receiver_workflow=agents["resource_manager"],
            objective="Schedule team meeting with resources",
            terms=meeting_terms,
            strategy_params={
                "strategy_type": "cooperative",
                "priority_weights": {
                    "duration": 0.2,
                    "time": 0.4,
                    "participants": 0.2,
                    "resources_needed": 0.2
                }
            }
        )
        negotiations.append(meeting_proposal)
        
        # Negotiation 2: Budget allocation
        budget_terms = {
            "amount": 1000,
            "purpose": "team meeting expenses",
            "timeline": "next_week",
            "department": "engineering"
        }
        
        budget_proposal = await self.agent_builder.initiate_negotiation(
            proposer_workflow=agents["resource_manager"],
            receiver_workflow=agents["budget_manager"],
            objective="Allocate budget for team meeting",
            terms=budget_terms,
            strategy_params={
                "strategy_type": "competitive",
                "priority_weights": {
                    "amount": 0.4,
                    "purpose": 0.2,
                    "timeline": 0.2,
                    "department": 0.2
                }
            }
        )
        negotiations.append(budget_proposal)
        
        # Negotiation 3: Task scheduling
        task_terms = {
            "preparation_time": 120,
            "dependencies": ["budget_approval", "room_booking"],
            "priority": "high",
            "assignee": "team_lead"
        }
        
        task_proposal = await self.agent_builder.initiate_negotiation(
            proposer_workflow=agents["scheduler"],
            receiver_workflow=agents["task_manager"],
            objective="Schedule meeting preparation tasks",
            terms=task_terms,
            strategy_params={
                "strategy_type": "balanced",
                "priority_weights": {
                    "preparation_time": 0.3,
                    "dependencies": 0.3,
                    "priority": 0.2,
                    "assignee": 0.2
                }
            }
        )
        negotiations.append(task_proposal)
        
        # Have supervisor evaluate all negotiations
        supervisor_result = await self.agent_builder.supervise_negotiations(
            proposals=negotiations,
            context={
                "risk_factors": {
                    "budget": {"threshold": 1500},
                    "time_conflict": {"threshold": 0.3}
                },
                "current_resources": {
                    "meeting_room": "available",
                    "projector": "available"
                },
                "department_budget": 5000
            }
        )
        
        assert supervisor_result["success"]
        decision = supervisor_result["decision"]
        
        # Verify decision structure
        assert "decision" in decision
        assert "reasoning" in decision
        assert "affected_agents" in decision
        assert "confidence_score" in decision
        
        # If modification needed, verify modified proposal
        if decision["decision"] == "modify":
            assert "modified_proposal" in supervisor_result
            modified = supervisor_result["modified_proposal"]
            
            # Verify that modified terms respect all constraints
            if "amount" in modified["terms"]:
                assert modified["terms"]["amount"] <= 1500  # budget risk threshold
                
        # Verify that the decision considers all agents
        affected_agents = set(decision["affected_agents"])
        assert len(affected_agents) >= 2  # At least two agents should be affected
        
        # Verify confidence score is reasonable
        assert 0 <= decision["confidence_score"] <= 1
        
    async def test_supervisor_conflict_resolution(self):
        """Test supervisor resolving conflicts between agents"""
        # Create conflicting agents
        agent1 = await self.agent_builder.create_workflow_from_description(
            description="Resource allocation agent 1",
            user_id="test_user"
        )
        
        agent2 = await self.agent_builder.create_workflow_from_description(
            description="Resource allocation agent 2",
            user_id="test_user"
        )
        
        # Create conflicting proposals
        proposal1 = await self.agent_builder.initiate_negotiation(
            proposer_workflow=agent1,
            receiver_workflow=agent2,
            objective="Resource allocation A",
            terms={
                "resource_id": "shared_resource_1",
                "time_slot": "morning",
                "duration": 120,
                "priority": "high"
            },
            strategy_params={"strategy_type": "competitive"}
        )
        
        proposal2 = await self.agent_builder.initiate_negotiation(
            proposer_workflow=agent2,
            receiver_workflow=agent1,
            objective="Resource allocation B",
            terms={
                "resource_id": "shared_resource_1",
                "time_slot": "morning",
                "duration": 90,
                "priority": "medium"
            },
            strategy_params={"strategy_type": "competitive"}
        )
        
        # Have supervisor resolve conflict
        result = await self.agent_builder.supervise_negotiations(
            proposals=[proposal1, proposal2],
            context={
                "resource_availability": {
                    "shared_resource_1": {
                        "morning": True,
                        "afternoon": True
                    }
                }
            }
        )
        
        assert result["success"]
        decision = result["decision"]
        
        # Verify conflict resolution
        if decision["decision"] == "modify":
            modified = result["modified_proposal"]
            # Check that modified proposal resolves the time slot conflict
            assert modified["terms"]["time_slot"] in ["morning", "afternoon"]
            # Check that higher priority request is respected
            if modified["terms"]["priority"] == "high":
                assert modified["terms"]["time_slot"] == "morning"
                
        # Verify reasoning includes conflict detection
        assert "conflict" in decision["reasoning"].lower()
        
    async def test_supervisor_optimization(self):
        """Test supervisor optimizing multiple proposals for best outcome"""
        # Create agents with complementary proposals
        agents = []
        proposals = []
        
        # Create 3 agents with complementary resource requests
        for i in range(3):
            agent = await self.agent_builder.create_workflow_from_description(
                description=f"Resource optimization agent {i+1}",
                user_id="test_user"
            )
            agents.append(agent)
            
            # Create proposals with different resource combinations
            proposal = await self.agent_builder.initiate_negotiation(
                proposer_workflow=agent,
                receiver_workflow=agents[0],  # First agent as receiver
                objective=f"Resource optimization {i+1}",
                terms={
                    "resources": [f"resource_{j}" for j in range(i, i+2)],
                    "utilization": 0.7 + (i * 0.1),
                    "cost": 100 * (i + 1),
                    "efficiency": 0.8 - (i * 0.1)
                },
                strategy_params={
                    "strategy_type": "cooperative",
                    "priority_weights": {
                        "utilization": 0.3,
                        "cost": 0.4,
                        "efficiency": 0.3
                    }
                }
            )
            proposals.append(proposal)
            
        # Have supervisor optimize the proposals
        result = await self.agent_builder.supervise_negotiations(
            proposals=proposals,
            context={
                "optimization_targets": {
                    "min_utilization": 0.8,
                    "max_cost": 250,
                    "min_efficiency": 0.7
                },
                "resource_dependencies": {
                    "resource_0": ["resource_1"],
                    "resource_1": ["resource_2"]
                }
            }
        )
        
        assert result["success"]
        decision = result["decision"]
        
        # Verify optimization result
        assert decision["confidence_score"] > 0.7  # High confidence in optimization
        
        if decision["decision"] == "modify":
            modified = result["modified_proposal"]
            terms = modified["terms"]
            
            # Verify optimized terms meet targets
            assert terms["utilization"] >= 0.8
            assert terms["cost"] <= 250
            assert terms["efficiency"] >= 0.7
            
            # Verify resource dependencies are maintained
            resources = terms["resources"]
            if "resource_0" in resources and "resource_1" not in resources:
                assert False, "Resource dependency violated"
