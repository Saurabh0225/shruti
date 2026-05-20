import React from "react";

function DepositCheck({ applicants, setApplicants, currentIndex, accountType, next }) {

  const data = applicants[currentIndex] || {};

  const handleChange = (e) => {
    const { name, value } = e.target;
    setApplicants((prev) => {
      const updated = [...prev];
      updated[currentIndex] = {
        ...updated[currentIndex],
        [name]: value
      };
      return updated;
    });
  };

  const handleNext = () => {
    if (!data.hasAccount) {
      alert("Please select an option");
      return;
    }
    if (data.hasAccount === "no") {
      alert("Please create a CASA account first");
      return;
    }
    if (!data.firstName || !data.surname || !data.branch || !data.accountNumber || !data.amount || !data.tenure || !data.pan || !data.aadhaar) {
      alert("Please fill all required fields");
      return;
    }
    next();
  };

  const isTD = accountType?.product === "TD";

  return (
    <div style={container}>
      <div style={card}>

        <h2 style={title}>Deposit Account (FD / RD)</h2>

        {}
        <div style={section}>
          <h3>Do you have an existing account?</h3>

          <div style={radioGroup}>
            <label>
              <input
                type="radio"
                name="hasAccount"
                value="yes"
                checked={data.hasAccount === "yes"}
                onChange={handleChange}
              /> Yes
            </label>

            <label>
              <input
                type="radio"
                name="hasAccount"
                value="no"
                checked={data.hasAccount === "no"}
                onChange={handleChange}
              /> No
            </label>
          </div>
        </div>

        {}
        {data.hasAccount === "yes" && (
          <div style={section}>
            <div style={sectionTitle}>Applicant & Deposit Details</div>
            
            <div style={grid}>
              <div style={{ gridColumn: "1 / -1" }}>
                <label style={labelStyle}>Surname *</label>
                <input name="surname" value={data.surname || ""} onChange={handleChange} style={input} placeholder="Last Name" />
              </div>
              <div style={{ gridColumn: "1 / -1" }}>
                <label style={labelStyle}>First Name *</label>
                <input name="firstName" value={data.firstName || ""} onChange={handleChange} style={input} placeholder="First Name" />
              </div>
              <div style={{ gridColumn: "1 / -1" }}>
                <label style={labelStyle}>Middle Name</label>
                <input name="middleName" value={data.middleName || ""} onChange={handleChange} style={input} placeholder="Middle Name" />
              </div>

              <div>
                <label style={labelStyle}>Branch *</label>
                <select name="branch" value={data.branch || ""} onChange={handleChange} style={input}>
                  <option value="">Select Branch</option>
                  <option>Mumbai</option>
                  <option>Pune</option>
                  <option>Delhi</option>
                  <option>Chennai</option>
                  <option>Bangalore</option>
                </select>
              </div>

              <div>
                <label style={labelStyle}>Existing A/C Number *</label>
                <input name="accountNumber" value={data.accountNumber || ""} onChange={handleChange} style={input} placeholder="Enter Account No." />
              </div>

              <div>
                <label style={labelStyle}>PAN Number *</label>
                <input name="pan" value={data.pan || ""} onChange={handleChange} style={{ ...input, textTransform: "uppercase" }} maxLength={10} placeholder="ABCDE1234F" />
              </div>

              <div>
                <label style={labelStyle}>Aadhaar Number *</label>
                <input name="aadhaar" type="password" value={data.aadhaar || ""} onChange={handleChange} style={input} maxLength={12} placeholder="••••••••••••" />
              </div>

              <div>
                <label style={labelStyle}>Deposit Amount (₹) *</label>
                <input name="amount" type="number" value={data.amount || ""} onChange={handleChange} style={input} placeholder="Enter Amount" />
              </div>

              <div>
                <label style={labelStyle}>Duration (Months) *</label>
                <input name="tenure" type="number" value={data.tenure || ""} onChange={handleChange} style={input} placeholder="Months" />
              </div>
            </div>

            {isTD && (
              <select
                name="interestType"
                value={data.interestType || ""}
                onChange={handleChange}
                style={input}
              >
                <option value="">Select Interest Type *</option>
                <option>Cumulative</option>
                <option>Non-Cumulative</option>
              </select>
            )}
          </div>
        )}

        <button onClick={handleNext} style={button}>
          Continue →
        </button>

      </div>
    </div>
  );
}



const container = {
  display: "flex",
  justifyContent: "center",
  padding: "30px"
};

const card = { width: "100%", maxWidth: "700px", background: "#fff", padding: "28px 32px", borderRadius: "12px", border: "1px solid #e5e7eb", boxShadow: "0 1px 4px rgba(0,0,0,0.06)" };
const title = { fontSize: "17px", fontWeight: 600, color: "#0a2540", margin: "0 0 20px", textAlign: "center" };
const section = { marginBottom: "20px" };
const sectionTitle = { fontSize: "11px", fontWeight: 600, letterSpacing: "0.08em", color: "#6b7280", textTransform: "uppercase", marginBottom: "12px", paddingBottom: "8px", borderBottom: "1px solid #f3f4f6" };
const grid = { display: "grid", gridTemplateColumns: "1fr 1fr", gap: "16px" };
const labelStyle = { display: "block", fontSize: "12px", fontWeight: 500, marginBottom: "5px", color: "#374151" };
const radioGroup = { display: "flex", gap: "20px", marginTop: "10px", fontSize: "14px" };
const input = { width: "100%", padding: "9px 12px", border: "1px solid #d1d5db", borderRadius: "6px", fontSize: "13px", color: "#111827", background: "#fff", outline: "none", boxSizing: "border-box" };
const button = { width: "100%", padding: "13px", background: "#0a2540", color: "#fff", border: "none", borderRadius: "8px", fontSize: "14px", fontWeight: 600, cursor: "pointer", marginTop: "20px", letterSpacing: "0.02em" };

export default DepositCheck;
