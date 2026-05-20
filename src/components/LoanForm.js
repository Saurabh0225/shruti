import React, { useState } from "react";

function LoanForm({ applicants, setApplicants, currentIndex, next }) {
  const [errors, setErrors] = useState({});
  const data = applicants[currentIndex] || {};

  const handleChange = (e) => {
    const { name, value: rawValue } = e.target;
    let value = rawValue;
    if (name === "pan") value = value.toUpperCase();
    
    setApplicants((prev) => {
      const updated = [...prev];
      updated[currentIndex] = {
        ...updated[currentIndex],
        [name]: value
      };
      return updated;
    });
    if (errors[name]) setErrors(prev => ({...prev, [name]: false}));
  };

  const validate = () => {
    const required = ["firstName", "surname", "mobile", "pan", "aadhaar", "loanAmount", "loanPurpose", "branch", "employmentType", "monthlyIncome"];
    const newErrors = {};
    required.forEach(k => {
      if (!data[k]) newErrors[k] = true;
    });
    setErrors(newErrors);
    return Object.keys(newErrors).length === 0;
  };

  const handleNext = () => {
    if (!validate()) return;
    next();
  };

  return (
    <div style={container}>
      <div style={card}>

        <div style={header}>
          <h2 style={title}>Loan Application</h2>
          <p style={subtitle}>Please provide accurate information for quick approval</p>
        </div>

        {}
        <Section title="Basic Details">
          <Input label="Surname *" name="surname" value={data.surname || ""} onChange={handleChange} error={errors.surname} />
          <Input label="First Name *" name="firstName" value={data.firstName || ""} onChange={handleChange} error={errors.firstName} />
          <Input label="Middle Name" name="middleName" value={data.middleName || ""} onChange={handleChange} />
          <Input label="Mobile *" name="mobile" value={data.mobile || ""} onChange={handleChange} error={errors.mobile} maxLength={10} />
          
          <div>
            <label style={labelStyle}>Branch *</label>
            <select name="branch" value={data.branch || ""} onChange={handleChange} style={input(errors.branch)}>
              <option value="">Select Branch</option>
              <option>Mumbai</option>
              <option>Pune</option>
              <option>Delhi</option>
              <option>Chennai</option>
              <option>Bangalore</option>
            </select>
          </div>
        </Section>

        {}
        <Section title="Residential Address">
          <Input label="Flat / Building *" name="loanFlat" value={data.loanFlat || ""} onChange={handleChange} />
          <Input label="Street / Area *" name="loanStreet" value={data.loanStreet || ""} onChange={handleChange} />
          <Input label="City *" name="loanCity" value={data.loanCity || ""} onChange={handleChange} />
          <Input label="PIN Code *" name="loanPin" value={data.loanPin || ""} onChange={handleChange} maxLength={6} />
        </Section>

        {}
        <Section title="KYC Details">
          <Input label="PAN Number *" name="pan" value={data.pan || ""} onChange={handleChange} error={errors.pan} maxLength={10} />
          <Input label="Aadhaar Number *" name="aadhaar" type="password" value={data.aadhaar || ""} onChange={handleChange} error={errors.aadhaar} maxLength={12} placeholder="••••••••••••" />
        </Section>

        {}
        <Section title="Employment & Income">
          <div>
            <label style={labelStyle}>Employment Type *</label>
            <select name="employmentType" value={data.employmentType || ""} onChange={handleChange} style={input(errors.employmentType)}>
              <option value="">Select Type</option>
              <option>Salaried</option>
              <option>Self-Employed Professional</option>
              <option>Self-Employed Business</option>
              <option>Student</option>
            </select>
          </div>
          <Input label="Monthly Income (₹) *" name="monthlyIncome" type="number" value={data.monthlyIncome || ""} onChange={handleChange} error={errors.monthlyIncome} />
          <Input label="Employer / Business Name" name="employerName" value={data.employerName || ""} onChange={handleChange} />
          <Input label="Work Experience (Years)" name="workExperience" type="number" value={data.workExperience || ""} onChange={handleChange} />
        </Section>

        {}
        <Section title="Loan Requirements">
          <Input label="Loan Amount Required (₹) *" name="loanAmount" type="number" value={data.loanAmount || ""} onChange={handleChange} error={errors.loanAmount} />
          <Input label="Expected Tenure (Months)" name="loanTenure" type="number" value={data.loanTenure || ""} onChange={handleChange} />
          
          <div style={{ gridColumn: "1 / -1" }}>
            <label style={labelStyle}>Loan Purpose / Reason *</label>
            <select name="loanPurpose" value={data.loanPurpose || ""} onChange={handleChange} style={input(errors.loanPurpose)}>
              <option value="">Select Purpose</option>
              <option>Home Purchase / Construction</option>
              <option>Vehicle Purchase</option>
              <option>Education</option>
              <option>Medical Emergency</option>
              <option>Business Expansion</option>
              <option>Debt Consolidation</option>
              <option>Other Personal Reason</option>
            </select>
          </div>
        </Section>

        {Object.keys(errors).length > 0 && (
          <div style={errorBanner}>⚠ Please fill all required fields before proceeding.</div>
        )}

        <button onClick={handleNext} style={button}>
          Save & Continue →
        </button>

      </div>
    </div>
  );
}


const Section = ({ title, children }) => (
  <div style={section}>
    <div style={sectionTitle}>{title}</div>
    <div style={grid}>{children}</div>
  </div>
);

const Input = ({ label, name, value, onChange, type="text", error, maxLength, placeholder }) => (
  <div>
    <label style={{ ...labelStyle, color: error ? "#dc2626" : "#374151" }}>{label}</label>
    <input type={type} name={name} value={value} onChange={onChange} style={input(error)} maxLength={maxLength} placeholder={placeholder} />
  </div>
);


const container = { display: "flex", justifyContent: "center", padding: "8px 0" };
const card = { width: "100%", maxWidth: "860px", background: "#fff", borderRadius: "12px", padding: "28px 32px", border: "1px solid #e5e7eb", boxShadow: "0 1px 4px rgba(0,0,0,0.06)" };
const header = { marginBottom: "24px", paddingBottom: "16px", borderBottom: "1px solid #f3f4f6" };
const title = { fontSize: "17px", fontWeight: 600, color: "#0a2540", margin: 0 };
const subtitle = { fontSize: "13px", color: "#6b7280", margin: "4px 0 0" };
const section = { marginBottom: "24px" };
const sectionTitle = { fontSize: "11px", fontWeight: 600, letterSpacing: "0.08em", color: "#6b7280", textTransform: "uppercase", marginBottom: "12px", paddingBottom: "8px", borderBottom: "1px solid #f3f4f6" };
const grid = { display: "grid", gridTemplateColumns: "1fr 1fr", gap: "16px" };
const labelStyle = { display: "block", fontSize: "12px", fontWeight: 500, marginBottom: "5px", color: "#374151" };
const input = (err) => ({ width: "100%", padding: "9px 12px", border: `1px solid ${err ? "#dc2626" : "#d1d5db"}`, borderRadius: "6px", fontSize: "13px", color: "#111827", background: err ? "#fef2f2" : "#fff", outline: "none", boxSizing: "border-box" });
const errorBanner = { background: "#fef2f2", border: "1px solid #fca5a5", borderRadius: "6px", padding: "10px 14px", fontSize: "13px", color: "#dc2626", marginBottom: "16px" };
const button = { width: "100%", padding: "13px", background: "#0a2540", color: "#fff", border: "none", borderRadius: "8px", fontSize: "14px", fontWeight: 600, cursor: "pointer", marginTop: "8px", letterSpacing: "0.02em" };

export default LoanForm;
