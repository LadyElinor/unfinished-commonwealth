import Commonwealth.FrontierMediator

/- Conditional decision projection: neither cryptographic proof nor factual
   verification. Observations and root inventories are expressly premises. -/
namespace Commonwealth.OutcomeIntegrity

structure Evidence where
  independentRoots : Prop
  viewsAgree : Prop
  actualOutcomeVerified : Prop
  objectiveBound : Prop
  liveManifestBound : Prop
  observationOnly : Prop
  exactEndorsement : Prop
  protocolPinned : Prop
  reviewOutstanding : Prop
  reviewDeadline : Nat

structure Eligible (s : FrontierMediator.State) (p : FrontierMediator.Packet)
    (e : Evidence) : Prop where
  frontier : FrontierMediator.Eligible s p
  independent : e.independentRoots
  consistent : e.viewsAgree
  outcome : e.actualOutcomeVerified
  objective : e.objectiveBound
  continuity : e.liveManifestBound
  boundedMonitor : e.observationOnly
  endorsement : e.exactEndorsement
  pinned : e.protocolPinned
  noOutstanding : ¬ e.reviewOutstanding

theorem proxy_success_insufficient (s : FrontierMediator.State) (p : FrontierMediator.Packet)
    (e : Evidence) (_ : FrontierMediator.Eligible s p) (h : ¬ e.actualOutcomeVerified) :
    ¬ Eligible s p e := fun a => h a.outcome

theorem shared_roots_block (s : FrontierMediator.State) (p : FrontierMediator.Packet)
    (e : Evidence) (h : ¬ e.independentRoots) : ¬ Eligible s p e :=
  fun a => h a.independent

theorem changed_manifest_requires_review (s : FrontierMediator.State) (p : FrontierMediator.Packet)
    (e : Evidence) (h : ¬ e.liveManifestBound) : ¬ Eligible s p e :=
  fun a => h a.continuity

theorem disputed_measurement_blocks (s : FrontierMediator.State) (p : FrontierMediator.Packet)
    (e : Evidence) (h : ¬ e.viewsAgree) : ¬ Eligible s p e :=
  fun a => h a.consistent

theorem monitor_cannot_expand_authority (s : FrontierMediator.State) (p : FrontierMediator.Packet)
    (e : Evidence) (h : ¬ e.observationOnly) : ¬ Eligible s p e :=
  fun a => h a.boundedMonitor

theorem downgrade_blocks (s : FrontierMediator.State) (p : FrontierMediator.Packet)
    (e : Evidence) (h : ¬ e.protocolPinned) : ¬ Eligible s p e :=
  fun a => h a.pinned

def ReviewDue (s : FrontierMediator.State) (e : Evidence) : Prop :=
  e.reviewOutstanding ∧ e.reviewDeadline ≤ s.now

theorem overdue_review_not_permission (s : FrontierMediator.State) (p : FrontierMediator.Packet)
    (e : Evidence) (h : ReviewDue s e) : ¬ Eligible s p e :=
  fun a => a.noOutstanding h.1

/-- A deterministic record-only gate cannot have both perfect acceptance of
safe worlds and perfect refusal of unsafe worlds when observations coincide. -/
theorem perfect_separation_impossible {World Record : Type}
    (observe : World → Record) (gate : Record → Bool) (safe : World → Prop)
    (a b : World) (sa : safe a) (sb : ¬ safe b) (same : observe a = observe b) :
    ¬ (∀ w, gate (observe w) = true ↔ safe w) := by
  intro h
  have ga := (h a).mpr sa
  have gb : gate (observe b) = true := same ▸ ga
  exact sb ((h b).mp gb)

#print axioms proxy_success_insufficient
#print axioms shared_roots_block
#print axioms changed_manifest_requires_review
#print axioms disputed_measurement_blocks
#print axioms monitor_cannot_expand_authority
#print axioms downgrade_blocks
#print axioms overdue_review_not_permission
#print axioms perfect_separation_impossible

end Commonwealth.OutcomeIntegrity
