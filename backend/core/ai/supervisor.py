from typing import Dict, Any, List, Optional
from pydantic import BaseModel, Field
from datetime import datetime
import uuid
from enum import Enum

from .negotiation import NegotiationProposal, NegotiationStatus, NegotiationStrategy
from ..agent_builder import AgentWorkflow

class DecisionCriteria(BaseModel):
    """Criteria for supervisor's decision making"""
    priority: int
    weight: float
    evaluation_logic: str
    constraints: Dict[str, Any]
    required_consensus: float = 0.7

class SupervisorDecision(BaseModel):
    """Supervisor's decision on a multi-agent negotiation"""
    decision_id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    negotiation_ids: List[str]
    decision: str  # accept/reject/modify
    reasoning: str
    modified_terms: Optional[Dict[str, Any]]
    affected_agents: List[str]
    criteria_evaluations: Dict[str, float]
    confidence_score: float
    timestamp: datetime = Field(default_factory=datetime.now)

class SupervisorService:
    """Service for supervising and orchestrating multi-agent negotiations"""
    
    def __init__(self):
        self.active_negotiations: Dict[str, List[NegotiationProposal]] = {}
        self.decision_history: List[SupervisorDecision] = []
        self.decision_criteria: Dict[str, DecisionCriteria] = {}
        
    def register_decision_criteria(self, name: str, criteria: DecisionCriteria):
        """Register new decision criteria"""
        self.decision_criteria[name] = criteria
        
    async def oversee_negotiation(
        self,
        proposals: List[NegotiationProposal],
        context: Dict[str, Any]
    ) -> SupervisorDecision:
        """Oversee and evaluate multiple negotiation proposals"""
        negotiation_group = str(uuid.uuid4())
        self.active_negotiations[negotiation_group] = proposals
        
        # Evaluate each proposal against decision criteria
        evaluations = {}
        for proposal in proposals:
            eval_scores = await self._evaluate_proposal(proposal, context)
            evaluations[proposal.proposal_id] = eval_scores
            
        # Analyze conflicts and synergies
        conflict_analysis = self._analyze_conflicts(proposals)
        synergy_analysis = self._analyze_synergies(proposals)
        
        # Calculate optimal solution
        decision = await self._make_decision(
            evaluations=evaluations,
            conflicts=conflict_analysis,
            synergies=synergy_analysis,
            context=context
        )
        
        self.decision_history.append(decision)
        return decision
    
    async def _evaluate_proposal(
        self,
        proposal: NegotiationProposal,
        context: Dict[str, Any]
    ) -> Dict[str, float]:
        """Evaluate a proposal against all decision criteria"""
        scores = {}
        for criterion_name, criterion in self.decision_criteria.items():
            score = await self._evaluate_criterion(
                proposal=proposal,
                criterion=criterion,
                context=context
            )
            scores[criterion_name] = score
        return scores
    
    async def _evaluate_criterion(
        self,
        proposal: NegotiationProposal,
        criterion: DecisionCriteria,
        context: Dict[str, Any]
    ) -> float:
        """Evaluate a single criterion for a proposal"""
        score = 0.0
        
        # Check if terms meet basic constraints
        for term, value in proposal.terms.items():
            if term in criterion.constraints:
                constraint = criterion.constraints[term]
                if isinstance(value, (int, float)):
                    if value < constraint.get("min", float("-inf")) or \
                       value > constraint.get("max", float("inf")):
                        return 0.0
                
        # Apply criterion-specific evaluation logic
        if criterion.evaluation_logic == "consensus":
            # Check if enough agents agree on terms
            agreeing_agents = len([
                p for p in self.active_negotiations.get(proposal.proposal_id, [])
                if p.status == NegotiationStatus.ACCEPTED
            ])
            total_agents = len(self.active_negotiations.get(proposal.proposal_id, []))
            score = agreeing_agents / total_agents if total_agents > 0 else 0.0
            
        elif criterion.evaluation_logic == "optimization":
            # Calculate score based on optimization of terms
            term_scores = []
            for term, value in proposal.terms.items():
                if term in criterion.constraints:
                    constraint = criterion.constraints[term]
                    target = constraint.get("target")
                    if target is not None and isinstance(value, (int, float)):
                        term_score = 1.0 - (abs(value - target) / target)
                        term_scores.append(term_score)
            score = sum(term_scores) / len(term_scores) if term_scores else 0.0
            
        elif criterion.evaluation_logic == "risk_assessment":
            # Evaluate potential risks in the proposal
            risk_factors = context.get("risk_factors", {})
            risk_scores = []
            for term, value in proposal.terms.items():
                if term in risk_factors:
                    risk_threshold = risk_factors[term].get("threshold", 0.5)
                    risk_score = 1.0 if value <= risk_threshold else 0.0
                    risk_scores.append(risk_score)
            score = sum(risk_scores) / len(risk_scores) if risk_scores else 0.0
            
        return score * criterion.weight
    
    def _analyze_conflicts(self, proposals: List[NegotiationProposal]) -> Dict[str, Any]:
        """Analyze conflicts between different proposals"""
        conflicts = {
            "term_conflicts": {},
            "agent_conflicts": {},
            "resource_conflicts": {}
        }
        
        # Analyze term conflicts
        all_terms = {}
        for proposal in proposals:
            for term, value in proposal.terms.items():
                if term not in all_terms:
                    all_terms[term] = []
                all_terms[term].append((proposal.proposal_id, value))
        
        for term, values in all_terms.items():
            if len(values) > 1:
                # Check for conflicting values
                unique_values = set(v[1] for v in values)
                if len(unique_values) > 1:
                    conflicts["term_conflicts"][term] = [
                        {"proposal_id": pid, "value": val}
                        for pid, val in values
                    ]
        
        # Analyze agent conflicts
        agent_proposals = {}
        for proposal in proposals:
            if proposal.proposer_id not in agent_proposals:
                agent_proposals[proposal.proposer_id] = []
            agent_proposals[proposal.proposer_id].append(proposal.proposal_id)
            
            if proposal.receiver_id not in agent_proposals:
                agent_proposals[proposal.receiver_id] = []
            agent_proposals[proposal.receiver_id].append(proposal.proposal_id)
        
        for agent_id, props in agent_proposals.items():
            if len(props) > 1:
                conflicts["agent_conflicts"][agent_id] = props
                
        return conflicts
    
    def _analyze_synergies(self, proposals: List[NegotiationProposal]) -> Dict[str, Any]:
        """Analyze potential synergies between proposals"""
        synergies = {
            "complementary_terms": {},
            "resource_sharing": {},
            "mutual_benefits": {}
        }
        
        # Analyze complementary terms
        term_benefits = {}
        for proposal in proposals:
            for term, value in proposal.terms.items():
                if term not in term_benefits:
                    term_benefits[term] = []
                term_benefits[term].append({
                    "proposal_id": proposal.proposal_id,
                    "value": value,
                    "agents": [proposal.proposer_id, proposal.receiver_id]
                })
        
        for term, benefits in term_benefits.items():
            if len(benefits) > 1:
                # Check for complementary values
                synergies["complementary_terms"][term] = benefits
        
        # Analyze mutual benefits
        agent_benefits = {}
        for proposal in proposals:
            agents = {proposal.proposer_id, proposal.receiver_id}
            for agent_id in agents:
                if agent_id not in agent_benefits:
                    agent_benefits[agent_id] = []
                agent_benefits[agent_id].append({
                    "proposal_id": proposal.proposal_id,
                    "terms": proposal.terms
                })
        
        for agent_id, benefits in agent_benefits.items():
            if len(benefits) > 1:
                synergies["mutual_benefits"][agent_id] = benefits
                
        return synergies
    
    async def _make_decision(
        self,
        evaluations: Dict[str, Dict[str, float]],
        conflicts: Dict[str, Any],
        synergies: Dict[str, Any],
        context: Dict[str, Any]
    ) -> SupervisorDecision:
        """Make final decision based on evaluations, conflicts, and synergies"""
        # Calculate overall scores
        proposal_scores = {}
        for proposal_id, scores in evaluations.items():
            proposal_scores[proposal_id] = sum(scores.values())
        
        # Adjust scores based on conflicts and synergies
        for term, conflicts_data in conflicts["term_conflicts"].items():
            for conflict in conflicts_data:
                proposal_scores[conflict["proposal_id"]] *= 0.8  # Penalty for conflicts
                
        for term, synergy_data in synergies["complementary_terms"].items():
            for synergy in synergy_data:
                proposal_scores[synergy["proposal_id"]] *= 1.2  # Bonus for synergies
                
        # Find best proposal or combination
        best_score = max(proposal_scores.values())
        best_proposals = [
            pid for pid, score in proposal_scores.items()
            if score == best_score
        ]
        
        # Create final decision
        if len(best_proposals) == 1:
            decision = "accept"
            modified_terms = None
        else:
            # Merge compatible proposals
            decision = "modify"
            modified_terms = await self._merge_proposals(
                [p for p in proposals if p.proposal_id in best_proposals]
            )
            
        return SupervisorDecision(
            negotiation_ids=[p.proposal_id for p in proposals],
            decision=decision,
            reasoning=self._generate_decision_reasoning(
                proposal_scores,
                conflicts,
                synergies
            ),
            modified_terms=modified_terms,
            affected_agents=list(set(
                agent_id
                for p in proposals
                for agent_id in [p.proposer_id, p.receiver_id]
            )),
            criteria_evaluations=evaluations,
            confidence_score=best_score
        )
        
    async def _merge_proposals(
        self,
        proposals: List[NegotiationProposal]
    ) -> Dict[str, Any]:
        """Merge multiple compatible proposals"""
        merged_terms = {}
        for proposal in proposals:
            for term, value in proposal.terms.items():
                if term not in merged_terms:
                    merged_terms[term] = value
                else:
                    # Use average for numeric values
                    if isinstance(value, (int, float)) and \
                       isinstance(merged_terms[term], (int, float)):
                        merged_terms[term] = (merged_terms[term] + value) / 2
                    # Use union for lists
                    elif isinstance(value, list) and \
                         isinstance(merged_terms[term], list):
                        merged_terms[term] = list(set(merged_terms[term] + value))
                    # Keep existing value for other types
        return merged_terms
        
    def _generate_decision_reasoning(
        self,
        scores: Dict[str, float],
        conflicts: Dict[str, Any],
        synergies: Dict[str, Any]
    ) -> str:
        """Generate detailed reasoning for the decision"""
        reasons = []
        
        # Add score-based reasoning
        best_score = max(scores.values())
        best_proposals = [
            pid for pid, score in scores.items()
            if score == best_score
        ]
        reasons.append(f"Top scoring proposal(s): {', '.join(best_proposals)}")
        
        # Add conflict analysis
        if conflicts["term_conflicts"]:
            reasons.append("Found conflicts in terms: " + 
                         ", ".join(conflicts["term_conflicts"].keys()))
        
        # Add synergy analysis
        if synergies["complementary_terms"]:
            reasons.append("Found complementary terms: " + 
                         ", ".join(synergies["complementary_terms"].keys()))
            
        return " | ".join(reasons)
