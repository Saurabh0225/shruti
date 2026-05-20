import React, { useState } from "react";
import ReCAPTCHA from "react-google-recaptcha";
import { submitApplication, uploadDocument, verifyKYC, verifyFraud, verifyAML } from "../services/api";

function ReviewSubmit({ applicants, accountType, next, setAppId }) {

  const [checked, setChecked] = useState(false);
  const [ckycChecked, setCkycChecked] = useState(false);
  const [termsChecked, setTermsChecked] = useState(false);
  const [captchaVerified, setCaptchaVerified] = useState(false);
  const [loading, setLoading] = useState(false);

  const recaptchaKey = process.env.REACT_APP_RECAPTCHA_KEY;

  const cleanApplicantsForSubmit = (applicants) => {
    return applicants.map((app) => {
      const {
        photoFile,
        photoPreview,
        signatureFile,
        signaturePreview,
        aadhaarFile,
        aadhaarPreview,
        panFile,
        panPreview,
        otherFile,
        otherPreview,
        ...rest
      } = app || {};
      return rest;
    });
  };

  const getDocumentUploads = (applicant) => {
    if (!applicant) return [];
    return [
      { type: "aadhaar", file: applicant.aadhaarFile },
      { type: "pan", file: applicant.panFile },
      { type: "other", file: applicant.otherFile },
      { type: "photo", file: applicant.photo },
      { type: "signature", file: applicant.signature },
    ].filter((entry) => entry.file);
  };

  const handleSubmit = async () => {
    const app = applicants[0] || {};

    if (!captchaVerified) {
      alert("Please verify the CAPTCHA");
      return;
    }

    if (!checked || !ckycChecked || !termsChecked) {
      alert("Please confirm all declarations and consents before submitting.");
      return;
    }

    const isLoan = accountType?.product === "Loan";
    if (!isLoan && (!app.pan || !app.aadhaar)) {
      alert("PAN and Aadhaar are compulsory");
      return;
    }

    setLoading(true);

    try {
      const payloadApplicants = cleanApplicantsForSubmit(applicants);
      const result = await submitApplication(payloadApplicants, accountType);
      const applicationId = result.application_id;

      if (applicationId) {
        if (typeof setAppId === 'function') {
          setAppId(applicationId);
        }

        const documentsToUpload = getDocumentUploads(app);
        if (documentsToUpload.length) {
          const uploadPromises = documentsToUpload.map((doc) =>
            uploadDocument(applicationId, doc.type, doc.file)
          );

          const uploadResults = await Promise.allSettled(uploadPromises);
          const failedUploads = uploadResults.filter((item) => item.status === "rejected");

          if (failedUploads.length > 0) {
            throw new Error("Some document uploads failed. Please try again.");
          }
        }

        await verifyKYC(applicationId);
        await verifyFraud(applicationId);
        await verifyAML(applicationId);
      }

      next();
    } catch (err) {
      alert("Failed to submit application: " + (err.message || "Unknown error"));
    } finally {
      setLoading(false);
    }
  };

  const show = (val) =>
    val !== undefined && val !== null && val !== "" ? val : "-";

  const Row = ({ label, value }) => (
    <div style={row}>
      <span style={labelStyle}>{label}</span>
      <span style={valueStyle}>{show(value)}</span>
    </div>
  );

  const app = applicants[0] || {};

  const isCASA = accountType?.product === "CASA";
  const isLoan = accountType?.product === "Loan";
  const isTD = accountType?.product === "TD";
  const isRD = accountType?.product === "RD";

  return (
    <div style={container}>
      <div style={card}>

        <h2 style={title}>Review & Confirm</h2>
        <p style={subtitle}>Please review all details before submitting</p>

        {}
        <Section title="Account Details">
          <Row
            label="Account Type"
            value={
              accountType?.product === "CASA"
                ? `${accountType.product} — ${accountType.type}`
                : accountType?.product
            }
          />
        </Section>

        {}
        {isCASA && (
          <>
            <Section title="Account Information">
              <Row label="Customer Type" value={app.customerType} />
              <Row label="Branch" value={app.branch} />
              <Row label="Currency" value={app.currency} />
            </Section>

            <Section title="Personal Details">
              <Row label="Full Name" value={`${app.firstName || ""} ${app.middleName || ""} ${app.surname || ""}`.trim()} />
              <Row label="DOB" value={app.dob} />
              <Row label="Gender" value={app.gender} />
              <Row label="Marital Status" value={app.maritalStatus} />
            </Section>

            <Section title="Contact Details">
              <Row label="Mobile" value={app.mobile} />
              <Row label="Email" value={app.email} />
            </Section>

            <Section title="Communication Address">
              <Row label="Address" value={`${app.commFlat || ""}, ${app.commStreet || ""}`} />
              <Row label="City / Dist" value={`${app.commCity || ""}, ${app.commDistrict || ""}`} />
              <Row label="State / PIN" value={`${app.commState || ""} - ${app.commPincode || ""}`} />
            </Section>

            <Section title="Permanent Address">
              {app.sameAddress ? (
                <div style={{ fontSize: "14px", color: "#666" }}>Same as Communication Address</div>
              ) : (
                <>
                  <Row label="Address" value={`${app.permFlat || ""}, ${app.permStreet || ""}`} />
                  <Row label="City / Dist" value={`${app.permCity || ""}, ${app.permDistrict || ""}`} />
                  <Row label="State / PIN" value={`${app.permState || ""} - ${app.permPincode || ""}`} />
                </>
              )}
            </Section>

            <Section title="Occupation & Income">
              <Row label="Occupation" value={app.occupation} />
              <Row label="Annual Income" value={app.annualIncome} />
              <Row label="Source" value={app.sourceOfFunds} />
            </Section>

            <Section title="FATCA Declaration">
              <Row label="Tax Resident Outside India?" value={app.fatca} />
              {app.fatca === "Yes" && (
                <>
                  <Row label="Country" value={app.taxCountry} />
                  <Row label="TIN" value={app.tin} />
                </>
              )}
            </Section>

            <Section title="KYC Details">
              <Row label="PAN" value={app.pan} />
              <Row label="Aadhaar" value={app.aadhaar} />
            </Section>

            <Section title="Account Operation">
              <Row label="Mode" value={app.operationMode} />
            </Section>

            <Section title="Services">
              <Row label="Net Banking" value={app?.services?.netBanking ? "Yes" : "No"} />
              <Row label="Mobile Banking" value={app?.services?.mobileBanking ? "Yes" : "No"} />
              <Row label="SMS Alerts" value={app?.services?.smsAlerts ? "Yes" : "No"} />
            </Section>

            <Section title="Funding">
              <Row label="Amount" value={app.amount} />
              <Row label="Mode" value={app.fundingMode} />
            </Section>
          </>
        )}

        {}
        {isLoan && (
          <>
            <Section title="Basic Details">
              <Row label="Full Name" value={`${app.firstName || ""} ${app.middleName || ""} ${app.surname || ""}`.trim()} />
              <Row label="Mobile" value={app.mobile} />
              <Row label="Branch" value={app.branch} />
            </Section>

            <Section title="Residential Address">
              <Row label="Address" value={`${app.loanFlat || ""}, ${app.loanStreet || ""}`} />
              <Row label="City / PIN" value={`${app.loanCity || ""} - ${app.loanPin || ""}`} />
            </Section>

            <Section title="KYC Details">
              <Row label="PAN" value={app.pan} />
              <Row label="Aadhaar" value={app.aadhaar ? "•••• •••• " + app.aadhaar.slice(-4) : "-"} />
            </Section>

            <Section title="Employment Details">
              <Row label="Employment Type" value={app.employmentType} />
              <Row label="Employer" value={app.employerName} />
              <Row label="Monthly Income" value={app.monthlyIncome} />
              <Row label="Experience" value={app.workExperience ? `${app.workExperience} Years` : "-"} />
            </Section>

            <Section title="Loan Details">
              <Row label="Loan Amount" value={app.loanAmount} />
              <Row label="Tenure" value={app.loanTenure ? `${app.loanTenure} Months` : "-"} />
              <Row label="Loan Purpose" value={app.loanPurpose} />
            </Section>
          </>
        )}

        {}
        {isTD && (
          <>
            <Section title="Applicant Details">
              <Row label="Full Name" value={`${app.firstName || ""} ${app.middleName || ""} ${app.surname || ""}`.trim()} />
              <Row label="Branch" value={app.branch} />
              <Row label="Existing A/C" value={app.accountNumber} />
            </Section>
            <Section title="KYC Details">
              <Row label="PAN" value={app.pan} />
              <Row label="Aadhaar" value={app.aadhaar ? "•••• •••• " + app.aadhaar.slice(-4) : "-"} />
            </Section>
            <Section title="Fixed Deposit Details">
              <Row label="Deposit Amount" value={app.amount} />
              <Row label="Tenure" value={app.tenure ? `${app.tenure} Months` : "-"} />
              <Row label="Interest Type" value={app.interestType} />
            </Section>
          </>
        )}

        {}
        {isRD && (
          <>
            <Section title="Applicant Details">
              <Row label="Full Name" value={`${app.firstName || ""} ${app.middleName || ""} ${app.surname || ""}`.trim()} />
              <Row label="Branch" value={app.branch} />
              <Row label="Existing A/C" value={app.accountNumber} />
            </Section>
            <Section title="KYC Details">
              <Row label="PAN" value={app.pan} />
              <Row label="Aadhaar" value={app.aadhaar ? "•••• •••• " + app.aadhaar.slice(-4) : "-"} />
            </Section>
            <Section title="Recurring Deposit Details">
              <Row label="Monthly Amount" value={app.amount} />
              <Row label="Tenure" value={app.tenure ? `${app.tenure} Months` : "-"} />
            </Section>
          </>
        )}

        {}
        <Section title="Nominee Details">
          {(app.nominees || [{}]).map((nom, i) => (
            <div key={i} style={{ marginBottom: i < (app.nominees?.length - 1) ? "15px" : 0, padding: "10px", border: "1px solid #f3f4f6", borderRadius: "8px" }}>
              <div style={{ fontWeight: "700", fontSize: "12px", color: "#1a73e8", marginBottom: "8px" }}>Nominee {i + 1}</div>
              <Row label="Name" value={nom.name} />
              <Row label="Relation" value={nom.relation} />
              <Row label="DOB" value={nom.dob} />
              <Row label="Contact" value={nom.contact} />
              <Row label="Share (%)" value={nom.share} />
              <Row label="Address" value={`${nom.nomFlat || ""}, ${nom.nomStreet || ""}, ${nom.nomCity || ""}, ${nom.nomState || ""} - ${nom.nomPincode || ""}`} />
              {nom.guardianName && (
                <div style={{ marginTop: "8px", padding: "8px", background: "#fffbeb", borderRadius: "6px" }}>
                  <div style={{ fontSize: "11px", fontWeight: "700", color: "#92400e" }}>Guardian (for Minor)</div>
                  <Row label="Guardian Name" value={nom.guardianName} />
                  <Row label="Relation" value={nom.guardianRelation} />
                </div>
              )}
            </div>
          ))}
        </Section>

        {}
        {(app?.photoPreview || app?.signaturePreview || app?.aadhaarPreview || app?.panPreview || app?.otherPreview) && (
          <Section title="Uploaded Documents & Images">
            <div style={{ ...imageRow, flexWrap: "wrap" }}>
              {app?.photoPreview && (
                <div style={imageWrap}>
                  <p style={imageLabel}>Photo</p>
                  <img src={app.photoPreview} alt="Applicant" style={image} />
                </div>
              )}
              {app?.signaturePreview && (
                <div style={imageWrap}>
                  <p style={imageLabel}>Signature</p>
                  <img src={app.signaturePreview} alt="Applicant signature" style={image} />
                </div>
              )}
              {app?.aadhaarPreview && (
                <div style={imageWrap}>
                  <p style={imageLabel}>Aadhaar</p>
                  <img src={app.aadhaarPreview} alt="Aadhaar" style={image} />
                </div>
              )}
              {app?.panPreview && (
                <div style={imageWrap}>
                  <p style={imageLabel}>PAN</p>
                  <img src={app.panPreview} alt="PAN" style={image} />
                </div>
              )}
              {app?.otherPreview && (
                <div style={imageWrap}>
                  <p style={imageLabel}>Other</p>
                  <img src={app.otherPreview} alt="Other Document" style={image} />
                </div>
              )}
            </div>
          </Section>
        )}

        {}
        {recaptchaKey ? (
          <div style={{ marginTop: "20px" }}>
            <ReCAPTCHA
              sitekey={recaptchaKey}
              onChange={() => setCaptchaVerified(true)}
              onExpired={() => setCaptchaVerified(false)}
            />
          </div>
        ) : (
          
          <div style={{ ...devCaptcha, whiteSpace: "nowrap", width: "fit-content" }}>
            <input
              type="checkbox"
              checked={captchaVerified}
              onChange={(e) => setCaptchaVerified(e.target.checked)}
            />
            <span style={{ color: "#888", fontSize: "13px" }}>
              [Dev mode] Click to simulate CAPTCHA (add REACT_APP_RECAPTCHA_KEY to .env for production)
            </span>
          </div>
        )}

        {}
        <div style={{ width: "100%", marginTop: "20px", display: "flex", flexDirection: "column", alignItems: "flex-start" }}>
          <div style={decl}>
            <input type="checkbox" id="confirm" onChange={(e) => setChecked(e.target.checked)} />
            <label htmlFor="confirm" style={{ cursor: "pointer" }}>I confirm that all the details entered above are correct and complete.</label>
          </div>
          <div style={decl}>
            <input type="checkbox" id="ckyc" onChange={(e) => setCkycChecked(e.target.checked)} />
            <label htmlFor="ckyc" style={{ cursor: "pointer" }}>I give my consent to fetch my KYC details from the CKYCR / UIDAI registry.</label>
          </div>
          <div style={decl}>
            <input type="checkbox" id="terms" onChange={(e) => setTermsChecked(e.target.checked)} />
            <label htmlFor="terms" style={{ cursor: "pointer" }}>I have read and agree to the Bank's Terms and Conditions and Schedule of Charges.</label>
          </div>
        </div>

        {}
        <button onClick={handleSubmit} style={button} disabled={loading}>
          {loading ? "Submitting application..." : "Submit Application"}
        </button>

      </div>
    </div>
  );
}


const Section = ({ title, children }) => (
  <div style={section}>
    <h4 style={{ color: "#003366", marginBottom: "8px" }}>{title}</h4>
    {children}
  </div>
);


const container = { display: "flex", justifyContent: "center", padding: "30px" };
const card = { width: "800px", background: "#fff", padding: "35px", borderRadius: "10px", boxShadow: "0 5px 20px rgba(0,0,0,0.1)" };
const title = { textAlign: "center", color: "#003366", marginBottom: "4px" };
const subtitle = { textAlign: "center", color: "#666", fontSize: "13px", marginBottom: "20px" };
const section = { marginTop: "15px", padding: "12px 0", borderBottom: "1px solid #eee" };
const row = { display: "flex", justifyContent: "space-between", padding: "5px 0", fontSize: "14px" };
const labelStyle = { fontWeight: "600", color: "#444" };
const valueStyle = { color: "#222" };
const button = { width: "100%", padding: "14px", background: "#28a745", color: "white", border: "none", borderRadius: "6px", marginTop: "20px", cursor: "pointer", fontSize: "15px" };
const decl = { display: "flex", alignItems: "center", gap: "12px", marginTop: "18px", fontSize: "14px", textAlign: "left", whiteSpace: "nowrap" };
const imageRow = { display: "flex", gap: "20px", marginTop: "10px" };
const imageWrap = { textAlign: "center" };
const imageLabel = { fontSize: "12px", color: "#666", marginBottom: "4px" };
const image = { width: "120px", height: "120px", objectFit: "cover", border: "1px solid #ccc", borderRadius: "6px" };
const devCaptcha = { marginTop: "20px", padding: "12px", background: "#fff8e1", border: "1px dashed #f0ad4e", borderRadius: "6px", display: "flex", alignItems: "center", gap: "10px", textAlign: "left" };

export default ReviewSubmit;
