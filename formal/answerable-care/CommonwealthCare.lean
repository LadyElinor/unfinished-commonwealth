import Commonwealth.Institutions
import Commonwealth.Review
import AnswerableCare.CareUnderPressure
import AnswerableCare.PressureCases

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
    unfold PaymentReview.careAllows mayApprove at approved
    cases result : (assess r.matter r.office r.appeal r.routes r.window r.alternate).assessment? with
    | none => simp [result, Id.run] at approved
    | some assessment =>
      simp [result, Id.run, Judgment.mayProceed, Judgment.authorized,
        Bool.and_eq_true_iff] at approved
      simp [Authority.active, asDelegation, Bool.and_eq_true_iff]
      obtain ⟨⟨⟨_, scope⟩, _⟩, _, ⟨⟨⟨_, first⟩, last⟩, live⟩⟩ := approved
      exact ⟨⟨⟨scope, first⟩, last⟩, live⟩

/-- The live A1 veto is the only additional refusal introduced by this composition. -/
theorem approval_agrees_unless_revoked (r : PaymentReview) (grant : Option PaymentMandate)
    (revoked : Bool) : approvalEligible r grant revoked = (!revoked && r.careAllows grant) := by
  cases revoked with
  | true => simp [approvalEligible, Authority.revocation_ends_mandate]
  | false =>
    cases h : r.careAllows grant with
    | false => simp [approvalEligible, h]
    | true => simp [approvalEligible, h, care_approval_has_active_delegation r grant h]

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

end Examples
end Commonwealth.Care
