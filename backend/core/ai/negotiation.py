from typing import Dict, Any, List, Optional
from pydantic import BaseModel, Field
from datetime import datetime
import uuid

class NegotiationStatus(str, Enum):
    PROPOSED = "proposed"
    COUNTER_OFFERED = "counter_offered"
    ACCEPTED = "accepted"
    REJECTED = "rejected"
    IN_PROGRESS = "in_progress"
    COMPLETED = "completed"
    FAILED = "failed"

class NegotiationProposal(BaseModel):
    """A proposal in a negotiation between agents"""
    proposal_id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    proposer_id: str
    receiver_id: str
    objective: str
    terms: Dict[str, Any]
    constraints: Dict[str, Any]
    priority: int = 1
    deadline: Optional[datetime] = None
    status: NegotiationStatus = NegotiationStatus.PROPOSED
    created_at: datetime = Field(default_factory=datetime.now)
    updated_at: datetime = Field(default_factory=datetime.now)
    context: Dict[str, Any] = Field(default_factory=dict)

class NegotiationStrategy(BaseModel):
    """Strategy for agent negotiation"""
    strategy_type: str  # e.g., "cooperative", "competitive", "balanced"
    priority_weights: Dict[str, float]
    concession_rate: float
    max_rounds: int
    timeout: int  # seconds
    fallback_options: List[Dict[str, Any]]
    
class NegotiationService:
    """Service for handling negotiations between agents"""
    
    def __init__(self):
        self.active_negotiations: Dict[str, NegotiationProposal] = {}
        self.negotiation_history: List[NegotiationProposal] = []
    
    async def initiate_negotiation(
        self,
        proposer_id: str,
        receiver_id: str,
        objective: str,
        terms: Dict[str, Any],
        strategy: NegotiationStrategy,
        context: Optional[Dict[str, Any]] = None
    ) -> NegotiationProposal:
        """Start a new negotiation between agents"""
        proposal = NegotiationProposal(
            proposer_id=proposer_id,
            receiver_id=receiver_id,
            objective=objective,
            terms=terms,
            constraints=strategy.priority_weights,
            context=context or {}
        )
        
        self.active_negotiations[proposal.proposal_id] = proposal
        return proposal
    
    async def evaluate_proposal(
        self,
        proposal: NegotiationProposal,
        strategy: NegotiationStrategy,
        agent_constraints: Dict[str, Any]
    ) -> Dict[str, Any]:
        """Evaluate a proposal based on strategy and constraints"""
        evaluation = {
            "acceptable": True,
            "score": 0.0,
            "issues": [],
            "suggested_modifications": {}
        }
        
        # Calculate proposal score based on priority weights and constraints
        total_score = 0
        for term, value in proposal.terms.items():
            if term in strategy.priority_weights:
                weight = strategy.priority_weights[term]
                constraint = agent_constraints.get(term, {})
                term_score = self._calculate_term_score(value, constraint)
                total_score += term_score * weight
                
                if term_score < 0.5:  # Below acceptable threshold
                    evaluation["issues"].append({
                        "term": term,
                        "score": term_score,
                        "reason": "Below acceptable threshold"
                    })
                    evaluation["suggested_modifications"][term] = self._suggest_modification(
                        value, constraint, strategy.concession_rate
                    )
        
        evaluation["score"] = total_score / sum(strategy.priority_weights.values())
        evaluation["acceptable"] = evaluation["score"] >= 0.7 and not evaluation["issues"]
        
        return evaluation
    
    async def make_counter_offer(
        self,
        original_proposal: NegotiationProposal,
        evaluation: Dict[str, Any],
        strategy: NegotiationStrategy
    ) -> NegotiationProposal:
        """Create a counter offer based on evaluation results"""
        new_terms = original_proposal.terms.copy()
        
        # Apply suggested modifications
        for term, modification in evaluation["suggested_modifications"].items():
            new_terms[term] = modification
        
        counter_proposal = NegotiationProposal(
            proposer_id=original_proposal.receiver_id,
            receiver_id=original_proposal.proposer_id,
            objective=original_proposal.objective,
            terms=new_terms,
            constraints=original_proposal.constraints,
            priority=original_proposal.priority,
            deadline=original_proposal.deadline,
            status=NegotiationStatus.COUNTER_OFFERED,
            context=original_proposal.context
        )
        
        self.active_negotiations[counter_proposal.proposal_id] = counter_proposal
        return counter_proposal
    
    async def accept_proposal(self, proposal_id: str) -> NegotiationProposal:
        """Accept a negotiation proposal"""
        if proposal_id not in self.active_negotiations:
            raise ValueError(f"Proposal {proposal_id} not found")
            
        proposal = self.active_negotiations[proposal_id]
        proposal.status = NegotiationStatus.ACCEPTED
        proposal.updated_at = datetime.now()
        
        self.negotiation_history.append(proposal)
        del self.active_negotiations[proposal_id]
        
        return proposal
    
    async def reject_proposal(self, proposal_id: str, reason: str) -> NegotiationProposal:
        """Reject a negotiation proposal"""
        if proposal_id not in self.active_negotiations:
            raise ValueError(f"Proposal {proposal_id} not found")
            
        proposal = self.active_negotiations[proposal_id]
        proposal.status = NegotiationStatus.REJECTED
        proposal.updated_at = datetime.now()
        proposal.context["rejection_reason"] = reason
        
        self.negotiation_history.append(proposal)
        del self.active_negotiations[proposal_id]
        
        return proposal
    
    def _calculate_term_score(self, value: Any, constraint: Dict[str, Any]) -> float:
        """Calculate score for a single term based on constraints"""
        # Implementation depends on term type and constraints
        # Example implementation for numeric values
        if isinstance(value, (int, float)):
            min_val = constraint.get("min", float("-inf"))
            max_val = constraint.get("max", float("inf"))
            target = constraint.get("target", (min_val + max_val) / 2)
            
            if value < min_val or value > max_val:
                return 0.0
                
            # Calculate distance from target normalized to [0,1]
            range_size = max_val - min_val
            distance = abs(value - target)
            return max(0.0, 1.0 - (distance / range_size))
            
        # Add more type-specific scoring logic as needed
        return 1.0  # Default score for unhandled types
    
    def _suggest_modification(
        self,
        current_value: Any,
        constraint: Dict[str, Any],
        concession_rate: float
    ) -> Any:
        """Suggest modification for a term value based on constraints"""
        # Implementation depends on term type and constraints
        # Example implementation for numeric values
        if isinstance(current_value, (int, float)):
            min_val = constraint.get("min", float("-inf"))
            max_val = constraint.get("max", float("inf"))
            target = constraint.get("target", (min_val + max_val) / 2)
            
            # Move value towards target based on concession rate
            diff = target - current_value
            adjustment = diff * concession_rate
            new_value = current_value + adjustment
            
            # Ensure value stays within constraints
            return max(min_val, min(max_val, new_value))
            
        # Add more type-specific modification logic as needed
        return current_value  # Default no modification for unhandled types
