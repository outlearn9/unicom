from typing import Dict, Any
from datetime import datetime, timedelta
import pytest
from ....core.agent_builder import AgentBuilder
from ....core.ai.negotiation import NegotiationProposal, NegotiationStatus, NegotiationStrategy

class TestAgentNegotiation:
    @pytest.fixture
    async def setup(self):
        """Setup test environment"""
        self.agent_builder = AgentBuilder()
        yield
        
    async def test_basic_negotiation(self):
        """Test basic negotiation between two agents"""
        # Create two agent workflows
        scheduler = await self.agent_builder.create_workflow_from_description(
            description="Schedule meetings and manage calendar",
            user_id="test_user"
        )
        
        task_manager = await self.agent_builder.create_workflow_from_description(
            description="Manage tasks and deadlines",
            user_id="test_user"
        )
        
        # Define negotiation terms
        terms = {
            "meeting_duration": 60,  # minutes
            "preferred_time": datetime.now() + timedelta(days=1),
            "priority": "high",
            "participants": ["user1", "user2"]
        }
        
        # Define negotiation strategy
        strategy = {
            "strategy_type": "cooperative",
            "priority_weights": {
                "meeting_duration": 0.3,
                "preferred_time": 0.4,
                "priority": 0.2,
                "participants": 0.1
            },
            "concession_rate": 0.2,
            "max_rounds": 3
        }
        
        # Start negotiation
        proposal = await self.agent_builder.initiate_negotiation(
            proposer_workflow=scheduler,
            receiver_workflow=task_manager,
            objective="Schedule team meeting",
            terms=terms,
            strategy_params=strategy
        )
        
        assert proposal.status == NegotiationStatus.PROPOSED
        assert proposal.proposer_id == scheduler.workflow_id
        assert proposal.receiver_id == task_manager.workflow_id
        
        # Handle negotiation as task manager
        result = await self.agent_builder.handle_negotiation(
            proposal=proposal,
            workflow=task_manager,
            strategy_params={
                "strategy_type": "cooperative",
                "priority_weights": {
                    "meeting_duration": 0.2,
                    "preferred_time": 0.5,
                    "priority": 0.2,
                    "participants": 0.1
                },
                "concession_rate": 0.1
            }
        )
        
        assert result["action"] in ["accept", "counter_offer", "reject"]
        if result["action"] == "counter_offer":
            assert result["proposal"].status == NegotiationStatus.COUNTER_OFFERED
            assert "evaluation" in result
        elif result["action"] == "accept":
            assert result["proposal"].status == NegotiationStatus.ACCEPTED
        else:
            assert result["proposal"].status == NegotiationStatus.REJECTED
            
    async def test_multi_round_negotiation(self):
        """Test negotiation with multiple rounds of counter offers"""
        # Create agent workflows
        content_creator = await self.agent_builder.create_workflow_from_description(
            description="Create and manage content",
            user_id="test_user"
        )
        
        reviewer = await self.agent_builder.create_workflow_from_description(
            description="Review and approve content",
            user_id="test_user"
        )
        
        # Initial terms
        terms = {
            "content_length": 2000,
            "deadline": datetime.now() + timedelta(days=3),
            "review_rounds": 2,
            "topic": "AI Trends 2025"
        }
        
        strategy = {
            "strategy_type": "balanced",
            "priority_weights": {
                "content_length": 0.3,
                "deadline": 0.3,
                "review_rounds": 0.2,
                "topic": 0.2
            },
            "concession_rate": 0.15,
            "max_rounds": 5
        }
        
        # Start negotiation
        proposal = await self.agent_builder.initiate_negotiation(
            proposer_workflow=content_creator,
            receiver_workflow=reviewer,
            objective="Content creation and review process",
            terms=terms,
            strategy_params=strategy
        )
        
        # Simulate multiple rounds of negotiation
        max_rounds = 5
        round_count = 0
        current_proposal = proposal
        
        while round_count < max_rounds:
            result = await self.agent_builder.handle_negotiation(
                proposal=current_proposal,
                workflow=reviewer if round_count % 2 == 0 else content_creator,
                strategy_params=strategy
            )
            
            if result["action"] in ["accept", "reject"]:
                break
                
            assert result["action"] == "counter_offer"
            current_proposal = result["proposal"]
            round_count += 1
            
        assert round_count < max_rounds, "Negotiation should reach conclusion within max rounds"
        
    async def test_negotiation_with_constraints(self):
        """Test negotiation with strict constraints"""
        # Create agent workflows
        buyer = await self.agent_builder.create_workflow_from_description(
            description="Purchase items within budget",
            user_id="test_user"
        )
        
        seller = await self.agent_builder.create_workflow_from_description(
            description="Sell items at profitable price",
            user_id="test_user"
        )
        
        # Set up negotiation with strict constraints
        terms = {
            "item_price": 1000,
            "quantity": 5,
            "delivery_time": 7,  # days
            "payment_terms": "net30"
        }
        
        # Buyer's constraints
        buyer.variables["negotiation_constraints"] = {
            "item_price": {"min": 800, "max": 1200, "target": 900},
            "quantity": {"min": 3, "max": 10, "target": 5},
            "delivery_time": {"min": 1, "max": 14, "target": 7}
        }
        
        # Seller's constraints
        seller.variables["negotiation_constraints"] = {
            "item_price": {"min": 950, "max": 1500, "target": 1100},
            "quantity": {"min": 5, "max": 20, "target": 10},
            "delivery_time": {"min": 5, "max": 21, "target": 14}
        }
        
        strategy = {
            "strategy_type": "competitive",
            "priority_weights": {
                "item_price": 0.4,
                "quantity": 0.3,
                "delivery_time": 0.2,
                "payment_terms": 0.1
            },
            "concession_rate": 0.1,
            "max_rounds": 4
        }
        
        # Start negotiation
        proposal = await self.agent_builder.initiate_negotiation(
            proposer_workflow=buyer,
            receiver_workflow=seller,
            objective="Purchase item batch",
            terms=terms,
            strategy_params=strategy
        )
        
        # Handle first round
        result = await self.agent_builder.handle_negotiation(
            proposal=proposal,
            workflow=seller,
            strategy_params=strategy
        )
        
        assert "evaluation" in result
        if result["action"] == "counter_offer":
            # Verify counter offer respects constraints
            counter_terms = result["proposal"].terms
            seller_constraints = seller.variables["negotiation_constraints"]
            
            assert counter_terms["item_price"] >= seller_constraints["item_price"]["min"]
            assert counter_terms["item_price"] <= seller_constraints["item_price"]["max"]
            assert counter_terms["quantity"] >= seller_constraints["quantity"]["min"]
            assert counter_terms["delivery_time"] >= seller_constraints["delivery_time"]["min"]
