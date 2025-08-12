    async def initiate_negotiation(
        self,
        proposer_workflow: AgentWorkflow,
        receiver_workflow: AgentWorkflow,
        objective: str,
        terms: Dict[str, Any],
        strategy_params: Dict[str, Any]
    ) -> NegotiationProposal:
        """Initiate a negotiation between two agent workflows"""
        strategy = NegotiationStrategy(
            strategy_type=strategy_params.get("strategy_type", "cooperative"),
            priority_weights=strategy_params.get("priority_weights", {}),
            concession_rate=strategy_params.get("concession_rate", 0.1),
            max_rounds=strategy_params.get("max_rounds", 5),
            timeout=strategy_params.get("timeout", 300),
            fallback_options=strategy_params.get("fallback_options", [])
        )
        
        return await self.negotiation_service.initiate_negotiation(
            proposer_id=proposer_workflow.workflow_id,
            receiver_id=receiver_workflow.workflow_id,
            objective=objective,
            terms=terms,
            strategy=strategy,
            context={
                "proposer_name": proposer_workflow.name,
                "receiver_name": receiver_workflow.name
            }
        )
        
    async def handle_negotiation(
        self,
        proposal: NegotiationProposal,
        workflow: AgentWorkflow,
        strategy_params: Dict[str, Any]
    ) -> Dict[str, Any]:
        """Handle an incoming negotiation proposal"""
        # Create strategy for this negotiation
        strategy = NegotiationStrategy(
            strategy_type=strategy_params.get("strategy_type", "cooperative"),
            priority_weights=strategy_params.get("priority_weights", {}),
            concession_rate=strategy_params.get("concession_rate", 0.1),
            max_rounds=strategy_params.get("max_rounds", 5),
            timeout=strategy_params.get("timeout", 300),
            fallback_options=strategy_params.get("fallback_options", [])
        )
        
        # Get agent's constraints from workflow variables
        agent_constraints = workflow.variables.get("negotiation_constraints", {})
        
        # Evaluate the proposal
        evaluation = await self.negotiation_service.evaluate_proposal(
            proposal=proposal,
            strategy=strategy,
            agent_constraints=agent_constraints
        )
        
        if evaluation["acceptable"]:
            # Accept the proposal
            return {
                "action": "accept",
                "proposal": await self.negotiation_service.accept_proposal(proposal.proposal_id)
            }
        elif len(evaluation["issues"]) > 0 and proposal.status != NegotiationStatus.COUNTER_OFFERED:
            # Make a counter offer
            counter_proposal = await self.negotiation_service.make_counter_offer(
                original_proposal=proposal,
                evaluation=evaluation,
                strategy=strategy
            )
            return {
                "action": "counter_offer",
                "proposal": counter_proposal,
                "evaluation": evaluation
            }
        else:
            # Reject if we can't make a counter offer or too many rounds
            return {
                "action": "reject",
                "proposal": await self.negotiation_service.reject_proposal(
                    proposal.proposal_id,
                    reason="Terms cannot be agreed upon"
                ),
                "evaluation": evaluation
            }
