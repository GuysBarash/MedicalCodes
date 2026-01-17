# Part 1 Task 2

## Row 4

### Use Case / Rule Condition

Emergency Department Services (CPT 99281-99285) must be provided in a hospital that has an ER emergency room (place of service - 23).

### Abstraction

```
IF
    <CPT1> IN (99281, 99282, 99283, 99284, 99285)
    AND NOT (<PLACE_OF_SERVICE> = 23)
THEN
    Reject
```

### Implementation (Pseudo-code)

```
IF
    L1.CPT IN ('99281', '99282', '99283', '99284', '99285')
    AND L1.POS != '23'
THEN
    REJECT L1 "Emergency Department Services (CPT 99281-99285) must be provided in hospital that have ER emergency room (place of service - 23)"
```

---

## Row 5

### Use Case / Rule Condition

Patient can get x-ray of Chest just from one provider on a single day.

[CPT codes: 71045, 71046, 71047, 71048]

### Abstraction

```
IF
    <CPT1> IN (71045, 71046, 71047, 71048)
    AND <CPT2> IN (71045, 71046, 71047, 71048)
    AND <DATE1> = <DATE2>
    AND <PROVIDER1> <> <PROVIDER2>
THEN
    Reject
```

### Implementation (Pseudo-code)

```
IF
    L1.CPT IN ('71045', '71046', '71047', '71048')
    AND L2.CPT IN ('71045', '71046', '71047', '71048')
    AND L1.SOD = L2.SOD
    AND L1.TIN != L2.TIN
THEN
    REJECT L2 "Patient can get x-ray of Chest just from one provider on a single day"
```

---

## Row 6

### Use Case / Rule Condition

When more than one x-ray view of the same anatomical area is performed on a single date of service, only the code with the higher number of views performed will be reimbursed.

(e.g., submitting a CPT code for a chest x-ray, single view and a CPT code for a chest x-ray, two views; only the code for two views will be reimbursed)

### Constants

| X-ray Type | Variable | CPT Codes |
|------------|----------|-----------|
| Chest X-ray CPTs | CHEST | {71045, 71046, 74047, 71048} |
| Abdomen X-ray CPTs | ABDMN | {74018, 74019, 74021, 74022} |
| Ribs X-ray CPTs | RIBS | {71100, 71101, 71110, 71111} |
| Cervical Spine CPTs | C_SPINE | {72040, 72050, 72052} |
| Thoracic Spine CPTs | T_SPINE | {72070, 72072, 72074} |
| Lumbar Spine CPTs | L_SPINE | {72100, 72110, 72114, 72120} |
| Thoracic+Lumbar CPTs | TL_SPIN | {72081, 72082, 72083, 72084} |
| Pelvis X-ray CPTs | PELVIS | {72170, 72190} |
| Hip Unilateral CPTs | HIP_U | {73501, 73502, 73503} |
| Hip Bilateral CPTs | HIP_B | {73521, 73522, 73523} |
| Knee X-ray CPTs | KNEE | {73560, 73562, 73564, 73565} |
| Shoulder X-ray CPTs | SHLDR | {73020, 73030} |
| Ankle X-ray CPTs | ANKLE | {73600, 73610} |
| Foot X-ray CPTs | FOOT | {73620, 73630} |
| Hand X-ray CPTs | HAND | {73120, 73130} |
| Wrist X-ray CPTs | WRIST | {73100, 73110} |
| Elbow X-ray CPTs | ELBOW | {73070, 73080} |
| Femur X-ray CPTs | FEMUR | {73551, 73552} |
| Skull X-ray CPTs | SKULL | {70250, 70260} |
| Sinuses X-ray CPTs | SINUS | {70210, 70220} |
| Mandible X-ray CPTs | MAND | {70100, 70110} |
| Mastoid X-ray CPTs | MAST | {70120, 70130} |
| Bone Survey CPTs | B_SURV | {77074, 77075, 77076} |

**GROUPS** = {CHEST, ABDMN, RIBS, C_SPINE, T_SPINE, L_SPINE, TL_SPIN, PELVIS, HIP_U, HIP_B, KNEE, SHLDR, ANKLE, FOOT, HAND, WRIST, ELBOW, FEMUR, SKULL, SINUS, MAND, MAST, B_SURV}

### Abstraction

```
IF
    CMS 1500 claim form contains <CPT_1 Xray> and <CPT_2 Xray>
    AND <CPT_1 Xray> and <CPT_2 Xray> on same day
    AND <CPT1> views is higher than <CPT2>
THEN
    Reject <CPT2>
```

### Implementation (Pseudo-code)

```
IF
    g IN GROUPS
    AND L1.CPT IN g
    AND L2.CPT IN g
    AND L1.DOS = L2.DOS
    AND VIEWS(L1.CPT) > VIEWS(L2.CPT)
THEN
    REJECT L2 "When more than one x-ray view of the same anatomical area is performed on a single date of service, only the code with the higher number of views performed will be reimbursed"
```

---

## Row 7

### Use Case / Rule Condition

The provider is responsible for covering all Evaluation and Management (E/M) services for up to 45 days following a primary operation (for example, CPT 54910), and these services should not be billed separately.

An exception applies if the patient returns due to an injury or for an unrelated operation. Injury-related cases can be identified by diagnostic codes that begin with the letter "I," and the provider may also indicate that a service is unrelated to the original procedure by appending modifier 78.

### Abstraction

```
PRIMARY_OPS = {54910}  // can be extended with more CPT codes
EM_SERVICES = {....}   // can be extended with more CPT codes

IF
    <CPT1> IN PRIMARY_OPS
    AND <CPT2> IN EM_SERVICES
    AND (
        (<DATE2> - <DATE1> <= 45 DAYS)
        AND NOT (<DIAG_CODE2> STARTS WITH 'I')
        AND NOT (<MODIFIER2> CONTAINS '78')
    )
THEN
    Reject <CPT2> "The provider is responsible for covering all Evaluation and Management (E/M) services for up to 45 days following a primary operation"
```

### Implementation (Pseudo-code)

```
IF
    L1.CPT IN PRIMARY_OPS
    AND L2.CPT IN EM_SERVICES
    AND (
        (DATEDIFF(L2.DOS, L1.DOS) <= 45)
        AND NOT (L2.DIAG_CODE LIKE 'I%')
        AND NOT ('78' IN L2.MODIFIERS)
    )
THEN
    REJECT L2 "The provider is responsible for covering all Evaluation and Management (E/M) services for up to 45 days following a primary operation"
```
