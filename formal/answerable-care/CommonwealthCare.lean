import AnswerableCare.Cases
import Commonwealth.OutcomeIntegrity
import AnswerableCare.OutcomeIntegrity
import Commonwealth.Institutions
import Commonwealth.Review
import Commonwealth.FrontierWarrant
import Commonwealth.FrontierMediator
import AnswerableCare.SafetyDisposition
import AnswerableCare.SafetyNotice
import AnswerableCare.CareUnderPressure
import AnswerableCare.PressureCases
import AnswerableCare.RetryCases

namespace Commonwealth.Care
open AnswerableCare CareUnderPressure

/-- Inputs for a payment decision at one review time. The live Commonwealth
revocation flag is supplied separately so withdrawing authority needs no change
to the dated care record. -/
structure PaymentReview where
  matter : Duty.Case
  office : Office
  appeal : Appeal
  routes : RouteFile
  window : Window
  alternate : Option Instruction
  grounds : PaymentGrounds

def PaymentReview.careAllows (r : PaymentReview) (grant : Option PaymentMandate) : Bool :=
  mayApprove r.matter r.office r.appeal r.routes r.window r.alternate r.grounds grant

/-- The common scope is the case ID. Care checks the office, complete proposal,
instruction, and selected destination before it permits approval. -/
def asDelegation (g : PaymentMandate) : Authority.Mandate :=
  ⟨g.mandate.approved.forCase, g.mandate.first, g.mandate.last, g.mandate.revokedAt⟩

def approvalEligible (r : PaymentReview) (grant : Option PaymentMandate) (revoked : Bool) : Bool :=
  Authority.active (grant.map asDelegation) r.matter.award.caseId r.window.now revoked &&
    r.careAllows grant

/-- Any instruction that passes the full care check already meets the shared
case and mandate window in A1, including its recorded revocation time. -/
theorem care_approval_has_active_delegation (r : PaymentReview) (grant : Option PaymentMandate)
    (approved : r.careAllows grant = true) :
    Authority.active (grant.map asDelegation) r.matter.award.caseId r.window.now false = true := by
  cases grant with
  | none =>
    simp [PaymentReview.careAllows, nomination_alone_cannot_supply_a_mandate] at approved
  | some g =>
    obtain ⟨scope, authorized⟩ := mayApprove_implies_authorized
      r.matter r.office r.appeal r.routes r.window r.alternate r.grounds g approved
    simp [Judgment.authorized, Bool.and_eq_true_iff] at authorized
    obtain ⟨⟨⟨_, first⟩, last⟩, live⟩ := authorized
    simpa [Authority.active, asDelegation, scope, Bool.and_eq_true_iff] using
      And.intro (And.intro first last) live

/-- The live A1 veto is the only additional refusal introduced by this composition. -/
theorem approval_agrees_unless_revoked (r : PaymentReview) (grant : Option PaymentMandate)
    (revoked : Bool) : approvalEligible r grant revoked = (!revoked && r.careAllows grant) := by
  cases revoked with
  | true => simp [approvalEligible, Authority.revocation_ends_mandate]
  | false =>
    cases h : r.careAllows grant with
    | false => simp [approvalEligible, h]
    | true => simp [approvalEligible, h, care_approval_has_active_delegation r grant h]

/-- Removing a suggested alternate cannot change the combined approval decision. -/
theorem eligibility_independent_of_alternate_hint (r : PaymentReview) (grant : Option PaymentMandate)
    (revoked : Bool) :
    approvalEligible r grant revoked = approvalEligible {r with alternate := none} grant revoked := by
  unfold approvalEligible PaymentReview.careAllows
  rw [approval_independent_of_alternate_hint r.matter r.office r.appeal r.routes r.window
    r.alternate r.grounds grant]

/-- For an outstanding attempt the office and both vetoes apply anew. -/
def retryEligible (r : PaymentReview) (prior : Retry.Attempt) (current : Retry.Check)
    (p : Retry.Papers) (revoked : Bool) : Bool :=
  approvalEligible r (some p.grant) revoked &&
    Retry.eligible r.matter prior current p r.appeal r.routes r.window r.grounds

theorem revocation_stops_retry (r : PaymentReview) (prior : Retry.Attempt)
    (c : Retry.Check) (p : Retry.Papers) : retryEligible r prior c p true = false := by
  simp [retryEligible, approval_agrees_unless_revoked]

theorem timeout_cannot_replace_confirmation (r : PaymentReview) (prior : Retry.Attempt)
    (c : Retry.Check) (p : Retry.Papers) (revoked : Bool) (h : c.finding = .unknown) :
    retryEligible r prior c p revoked = false := by
  simp [retryEligible, Retry.silence_never_clears _ _ _ _ _ _ _ _ h]

section Examples
open PressureCases

private def review (s : Duty.Case) (book : RouteFile) : PaymentReview :=
  ⟨s, 3, appeal, book, window 2, none, grounds direction⟩

/-- With the same unpaid award and recorded mandate, a verified route can proceed.
Either live revocation or a new objection blocks that approval. A separately
verified alternate with its own grounds and mandate remains eligible. The payer and
reviewer still have work after the person declines contact. -/
theorem challenged_payment_retains_office_duties :
    let left := Duty.depart owing 1
    let clean := review left (file.record verified)
    let challenged := review left contested
    let rerouted := {challenged with
      routes := contested.record otherVerified
      alternate := some alternate
      grounds := grounds alternate}
    let grant := some (mandate direction)
    approvalEligible clean grant false = true ∧
    approvalEligible clean grant true = false ∧
    approvalEligible challenged grant false = false ∧
    approvalEligible rerouted (some (mandate alternate)) false = true ∧
    assigned (assess left 3 appeal rerouted.routes rerouted.window rerouted.alternate)
      4 (.reviewChallenge objection) (.byTime 3) = true ∧
    (⟨3, .verifyPayment⟩ : Duty.Job) ∈ Duty.jobs left 2 ∧
    Duty.mayInitiateContact left Cases.leaveChoices 3 2 = false := by decide

/-- The file contains both verified directions for the same unpaid award.
Omitting the alternate field or swapping the primary leaves the selection due. -/
theorem an_omitted_verified_destination_still_requires_selection :
    let both := (file.record verified).record otherVerified
    let payment := fun (i : Instruction) (alt : Option Instruction) =>
      ({ (review owing both) with
          appeal := {appeal with instruction := i}
          alternate := alt
          grounds := grounds i } : PaymentReview)
    routeStatus both direction 2 = .verified ∧ routeStatus both alternate 2 = .verified ∧
    approvalEligible (payment direction (some alternate)) (some (mandate direction)) false = false ∧
    approvalEligible (payment direction none) (some (mandate direction)) false = false ∧
    approvalEligible (payment alternate none) (some (mandate alternate)) false = false := by decide

/-- A route first verified at tick 3 cannot support the earlier choice.
At tick 3 the record can be cited in a fresh choice covering both destinations. -/
theorem later_confirmation_requires_a_new_selection :
    let late := confirmation alternate 18 3 3 7
    let book := (file.record verified).record late
    let payment : PaymentReview :=
      ⟨owing, 3, appeal, book, window 3, none, grounds alternate⟩
    let selectAt := fun t =>
      let selection : Selection := ⟨[(direction, verified), (alternate, late)], alternate, t, 91⟩
      some { (mandate alternate) with selection := some selection }
    routeStatus book alternate 1 = .unverified ∧
    routeStatus book alternate 3 = .verified ∧
    approvalEligible payment (selectAt 1) false = false ∧
    approvalEligible payment (selectAt 3) false = true := by decide

/-- The M1 check concerns the repaired route directory. Two possible receiving
records for the same award agree on that check and differ on delivery. -/
theorem a_supported_repair_leaves_delivery_to_the_receiving_record :
    let criterion := "case 42 route directory restored"
    let repair : Repair.Episode := ⟨some 1, criterion, "controller", "implementer",
      [⟨2, criterion, "reviewer", .pass⟩]⟩
    let credited := credit owing 2 16 award.amount
    Repair.assess repair = .supported ∧
    Duty.delivery owing = .outstanding ∧ Duty.delivery credited = .exactCredit ∧
    (⟨3, .verifyPayment⟩ : Duty.Job) ∈ Duty.jobs owing 2 ∧
    (⟨3, .verifyPayment⟩ : Duty.Job) ∉ Duty.jobs credited 2 := by decide

theorem retry_requires_both_screens :
    let r : PaymentReview :=
      ⟨RetryCases.next,8,appeal,file.record verified,window 4,none,grounds direction⟩
    let p := RetryCases.fresh
    let unknown := RetryCases.seen .unknown
    approvalEligible r (some p.grant) false = true ∧
    retryEligible r RetryCases.prior unknown {p with basis := unknown} false = false ∧
    retryEligible r RetryCases.prior p.basis p false = true ∧
    retryEligible r RetryCases.prior p.basis p true = false := by decide

end Examples
end Commonwealth.Care

namespace Commonwealth.Care.SafetyBridge

/-- A notice assessed material and still open must enter the live objection
register. This premise has to be established by the responsible office, not
inferred from the report's existence. -/
theorem material_notice_stays_frontier
    (w : AnswerableCare.SafetyNotice.Work)
    (r : Commonwealth.FrontierWarrant.Review)
    (s : Commonwealth.FrontierWarrant.Live)
    (material : Prop)
    (bound : s.objectionOpen ↔ (material ∧ w.resolved = false))
    (relevant : material) (pending : w.resolved = false) :
    ¬ Commonwealth.FrontierWarrant.Eligible r s := by
  exact Commonwealth.FrontierWarrant.objection_blocks r s (bound.mpr ⟨relevant, pending⟩)

end Commonwealth.Care.SafetyBridge

namespace Commonwealth.Care.SafetyBridge

/-- The association between the independent work register and the mediator's
hold register is an explicit implementation obligation. A missing authenticated
disposition must not be bypassed by supplying resolved=true. -/
theorem outstanding_notice_stays_mediator
    (w : AnswerableCare.SafetyNotice.Work)
    (d : Option AnswerableCare.SafetyDisposition.Disposition)
    (s : Commonwealth.FrontierMediator.State)
    (p : Commonwealth.FrontierMediator.Packet)
    (bound : AnswerableCare.SafetyDisposition.Outstanding w d s.checkpoint s.now →
      s.holds ≠ [])
    (pending : AnswerableCare.SafetyDisposition.Outstanding w d s.checkpoint s.now) :
    ¬ Commonwealth.FrontierMediator.Eligible s p :=
  Commonwealth.FrontierMediator.open_hold_blocks s p (bound pending)

end Commonwealth.Care.SafetyBridge

namespace Commonwealth.Care.OutcomeBridge

/-- The precise association of actual verified outcome with receiving-side
fulfillment is an explicit premise, not implied by a favorable score. -/
theorem unfulfilled_duty_blocks_outcome_claim
    (award : AnswerableCare.Duty.Award) (objective manifest : Nat)
    (claim : AnswerableCare.OutcomeIntegrity.Claim)
    (s : Commonwealth.FrontierMediator.State)
    (p : Commonwealth.FrontierMediator.Packet)
    (e : Commonwealth.OutcomeIntegrity.Evidence)
    (bind : e.actualOutcomeVerified →
      AnswerableCare.OutcomeIntegrity.VerifiedFulfillment award objective manifest claim)
    (pending : AnswerableCare.OutcomeIntegrity.Outstanding award objective manifest claim) :
    ¬ Commonwealth.OutcomeIntegrity.Eligible s p e :=
  fun approved => pending (bind approved.outcome)

end Commonwealth.Care.OutcomeBridge

namespace Commonwealth.Care.CascadeTransfer
open AnswerableCare

/-- The successor accepts at tick 3. A live revocation at tick 5 cuts off
the case delegation. It is not a payment receipt or a reassignment. -/
def successor : Duty.Case :=
  Duty.transfer AnswerableCare.Cases.left (AnswerableCare.Cases.transferTo AnswerableCare.Cases.left 8 3 9)

def delegation : Option Authority.Mandate := some ⟨42, 3, 10, none⟩

theorem veto_with_open_work :
    Authority.active delegation successor.award.caseId 5 false = true ∧
    Authority.active delegation successor.award.caseId 5 true = false ∧
    successor.payer = 8 ∧ successor.nextReview = 9 ∧ successor.escalationOwner = 5 ∧
    Duty.jobs successor 5 = [⟨8, .verifyPayment⟩, ⟨4, .investigateRule⟩] ∧
    Duty.jobs successor 8 = [⟨8, .verifyPayment⟩, ⟨4, .investigateRule⟩] ∧
    Duty.jobs successor 9 =
      [⟨8, .verifyPayment⟩, ⟨4, .investigateRule⟩, ⟨5, .escalateReview⟩] := by decide

/-- The receiving record is independent of the delegation. A verified credit
removes payment verification alone. The rule inquiry still reaches escalation. -/
theorem receipt_does_not_restore_delegation :
    let credited := AnswerableCare.Cases.accept successor AnswerableCare.Cases.full
    Authority.active delegation credited.award.caseId 5 true = false ∧
    Duty.delivery credited = .exactCredit ∧
    Duty.jobs credited 5 = [⟨4, .investigateRule⟩] ∧
    Duty.jobs credited 9 = [⟨4, .investigateRule⟩, ⟨5, .escalateReview⟩] ∧
    Duty.mayInitiateContact credited AnswerableCare.Cases.leaveChoices 8 5 = false := by decide

end Commonwealth.Care.CascadeTransfer
