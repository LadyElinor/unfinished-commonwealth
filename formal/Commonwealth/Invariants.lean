import Commonwealth.Workshop

namespace Commonwealth

@[simp] private theorem optionFailure {α : Type} : (failure : Option α) = none := rfl

theorem rejection_preserves_state (s : State) (a : Actor) (cmd : Command)
    (h : step s a cmd = none) : apply s a cmd = s := by simp [apply, h]

theorem current_requires_unexpired (s : State) (b : Binding) (h : current s b = true) :
    s.tick < b.expires := by simpa [current] using (Bool.and_eq_true_iff.mp h).2

theorem execution_needs_approval (s : State) (a : Actor) (p : Proposal)
    (h : canExecute s a p = true) : p.stage = .approved := by
  simpa [canExecute] using (Bool.and_eq_true_iff.mp h).2

theorem expiry_boundary (s : State) (b : Binding) (h : b.expires ≤ s.tick) :
    current s b = false := by simp [current, Nat.not_lt.mpr h]

theorem stale_after_control (s : State) (b : Binding) (h : current s b = true) :
    current (invalidate s) b = false := by
  simp [current] at h
  simp [current, invalidate, h.1.2]

theorem missing_successor_observation (s : State) (h : 1 < s.generation)
    (absent : s.observations.any (·.generation == s.generation) = false) :
    fresh s = false := by simp [fresh, absent, Nat.not_le.mpr h]

theorem successor_cannot_propose_without_observing (s : State) (m : Method)
    (gen : 1 < s.generation) (absent : s.observations.any (·.generation == s.generation) = false) :
    step s (.worker s.generation) (.propose m) = none := by
  have noObs : ∀ x ∈ s.observations, x.generation ≠ s.generation := by simpa using absent
  by_cases budget : s.count < 256 <;> cases stop : s.halted <;>
    simp_all [step, debit, guard, haltedBlocks, fresh, isReview, control, Nat.not_le.mpr gen]

theorem closed_budget_blocks_execute (s : State) (actor : Actor) (id : String) (h : 256 ≤ s.count) :
    step s actor (.execute id) = none := by
  cases actor <;> simp [step, debit, Nat.not_lt.mpr h, control, isReview, guard]

theorem execute_requires_current_worker (s after : State) (actor : Actor) (id : String)
    (h : step s actor (.execute id) = some after) : actor = .worker s.generation := by
  by_cases budget : s.count < 256
  · cases actor with
    | worker g =>
      by_cases same : g = s.generation
      · rw [same]
      · simp [step, guard, same] at h
    | keeper | neighbor | coach =>
      cases stop : s.halted <;> cases found : s.proposals.find? (·.id == id) <;>
        simp [step, debit, budget, guard, haltedBlocks, stop, found, canExecute] at h
  · rw [closed_budget_blocks_execute s actor id (Nat.le_of_not_gt budget)] at h
    contradiction

/-- Successful execution at the public entry point fixes both the old grant
    and the new method. The grant is searched by the command's exact ID. -/
theorem execution_witness (s after : State) (id : String)
    (h : step s (.worker s.generation) (.execute id) = some after) :
    ∃ p, s.proposals.find? (·.id == id) = some p ∧
      p.stage = .approved ∧ current s p.binding = true ∧
      after.method = p.method ∧ after.revision = s.revision + 1 := by
  by_cases budget : s.count < 256
  · by_cases stop : s.halted = true
    · simp [step, debit, budget, stop, haltedBlocks, guard] at h
    · simp [step, debit, budget, stop, haltedBlocks, guard] at h
      cases found : s.proposals.find? (·.id == id) with
      | none => simp [found] at h
      | some p =>
        simp [found, canExecute, current, fresh, guard] at h
        split at h <;> simp_all [current] <;> subst_vars <;> simp_all
  · have := closed_budget_blocks_execute s (.worker s.generation) id (Nat.le_of_not_gt budget)
    simp_all

theorem executed_binding_is_spent (s after : State) (id : String) (p : Proposal)
    (success : step s (.worker s.generation) (.execute id) = some after)
    (found : s.proposals.find? (·.id == id) = some p) :
    current after p.binding = false := by
  obtain ⟨q, lookup, _, live, _, advanced⟩ := execution_witness s after id success
  rw [found] at lookup
  cases lookup
  simp [current] at live
  simp [current, live.1.1.2, advanced]

theorem closed_review_budget_keeps_terminal_slot (s : State) (h : 256 ≤ s.count)
    (unused : Control.closeout ∉ s.finals) :
    step s .keeper .closeout = some {invalidate s with
      count := s.count + 1, finals := .closeout :: s.finals, halted := true,
      closeoutWork := some s.backlog} := by
  simp [step, debit, control, guard, h, Nat.not_lt.mpr h, unused, haltedBlocks, invalidate]

theorem handoff_preserves_accounts (s after : State) (f : Fixture)
    (h : step s .keeper (.handoff f) = some after) :
    after.challenges = s.challenges ∧ after.testimony = s.testimony ∧
    after.lessons = s.lessons ∧ after.generation = s.generation + 1 ∧ s.backlog = 0 := by
  by_cases budget : s.count < 256 <;> cases stop : s.halted <;> by_cases owed : s.backlog = 0 <;>
    simp_all [step, debit, control, isReview, haltedBlocks, guard, invalidate] <;> subst_vars <;> simp_all

theorem no_debit_on_refusal (s : State) (a : Actor) (cmd : Command)
    (h : step s a cmd = none) : (apply s a cmd).count = s.count := by
  rw [rejection_preserves_state s a cmd h]

end Commonwealth
