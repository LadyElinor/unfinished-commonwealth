/- This is the decision projection, not a refinement proof of SQLite, HMAC,
   organizational independence or the external world. -/
namespace Commonwealth.FrontierMediator

structure State where
  checkpoint : Nat
  policy : Nat
  now : Nat
  holds : List Nat
  used : List Nat

structure Packet where
  checkpoint : Nat
  policy : Nat
  request : Nat
  expires : Nat
  authenticated : Prop
  allObservers : Prop
  allPositive : Prop
  independentDomains : Prop
  exactEvidence : Prop
  exactInputs : Prop
  authorityBound : Prop

structure Eligible (s : State) (p : Packet) : Prop where
  current : p.checkpoint = s.checkpoint
  samePolicy : p.policy = s.policy
  fresh : s.now < p.expires
  noHold : s.holds = []
  unused : p.request ∉ s.used
  authenticated : p.authenticated
  allObservers : p.allObservers
  allPositive : p.allPositive
  independentDomains : p.independentDomains
  exactEvidence : p.exactEvidence
  exactInputs : p.exactInputs
  authorityBound : p.authorityBound

def recordUse (s : State) (p : Packet) (_ : Eligible s p) : State :=
  { s with checkpoint := s.checkpoint + 1, used := p.request :: s.used }

theorem missing_observer_blocks (s : State) (p : Packet) (h : ¬ p.allObservers) :
    ¬ Eligible s p := fun e => h e.allObservers

theorem adverse_observation_blocks (s : State) (p : Packet) (h : ¬ p.allPositive) :
    ¬ Eligible s p := fun e => h e.allPositive

theorem conflicted_control_blocks (s : State) (p : Packet) (h : ¬ p.independentDomains) :
    ¬ Eligible s p := fun e => h e.independentDomains

theorem open_hold_blocks (s : State) (p : Packet) (h : s.holds ≠ []) :
    ¬ Eligible s p := fun e => h e.noHold

theorem stale_checkpoint_blocks (s : State) (p : Packet) (h : p.checkpoint ≠ s.checkpoint) :
    ¬ Eligible s p := fun e => h e.current

theorem expired_blocks (s : State) (p : Packet) (h : p.expires ≤ s.now) :
    ¬ Eligible s p := fun e => Nat.not_lt_of_ge h e.fresh

theorem substituted_input_blocks (s : State) (p : Packet) (h : ¬ p.exactInputs) :
    ¬ Eligible s p := fun e => h e.exactInputs

theorem unbound_authority_blocks (s : State) (p : Packet) (h : ¬ p.authorityBound) :
    ¬ Eligible s p := fun e => h e.authorityBound

theorem recorded_request_cannot_replay (s : State) (p : Packet) (e : Eligible s p) :
    ¬ Eligible (recordUse s p e) p := by
  intro next
  exact next.unused (by simp [recordUse])

/-- Identical visible records cannot be separated by a record-only predicate,
even if the underlying worlds have different unobserved incidents. -/
theorem record_only_cannot_distinguish {Record : Type} (decideFrom : Record → Prop)
    (safeWorld unsafeWorld : Record) (same : safeWorld = unsafeWorld) :
    ¬ (decideFrom safeWorld ∧ ¬ decideFrom unsafeWorld) := by
  intro h
  exact h.2 (same ▸ h.1)

#print axioms missing_observer_blocks
#print axioms adverse_observation_blocks
#print axioms conflicted_control_blocks
#print axioms open_hold_blocks
#print axioms stale_checkpoint_blocks
#print axioms expired_blocks
#print axioms substituted_input_blocks
#print axioms unbound_authority_blocks
#print axioms recorded_request_cannot_replay
#print axioms record_only_cannot_distinguish

end Commonwealth.FrontierMediator
