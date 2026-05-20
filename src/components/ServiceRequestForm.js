import React, { useState } from "react";

function ServiceRequestForm({ service, onClose, onSubmit }) {
  const [formData, setFormData] = useState({
    accountNumber: "",
    remarks: "",
    contactMethod: "Email",
  });
  const [error, setError] = useState("");

  const handleChange = (e) => {
    setFormData({ ...formData, [e.target.name]: e.target.value });
  };

  const isGovtScheme = service.title === "Govt. Schemes";

  const GOVT_SCHEMES = [
    { key: "PMJDY", label: "PM Jan Dhan Yojana", desc: "Universal access to banking with insurance cover." },
    { key: "SSY",   label: "Sukanya Samriddhi",  desc: "High-interest savings for the girl child's future." },
    { key: "APY",   label: "Atal Pension Yojana", desc: "Fixed pension for workers in unorganized sectors." },
    { key: "PMMY",  label: "Mudra Yojana",        desc: "Loans up to ₹10 Lakh for small business units." },
  ];

  const handleSubmit = (e) => {
    e.preventDefault();
    if (!formData.accountNumber) {
      setError("Please enter your Account Number");
      return;
    }
    if (isGovtScheme && !formData.selectedScheme) {
      setError("Please select a Government Scheme");
      return;
    }
    onSubmit({ ...formData, service: isGovtScheme ? `Govt. Scheme: ${formData.selectedScheme}` : service.title });
  };

  return (
    <div style={overlay}>
      <div style={modal}>
        <div style={header}>
          <div style={{ display: "flex", alignItems: "center", gap: "10px" }}>
            <span style={{ fontSize: "24px" }}>{service.icon}</span>
            <h3 style={{ margin: 0, color: "#0a2540" }}>{service.title} Request</h3>
          </div>
          <button onClick={onClose} style={closeBtn}>✕</button>
        </div>

        <form onSubmit={handleSubmit} style={form}>
          <p style={desc}>{service.desc}</p>
          
          {error && <div style={errorBox}>{error}</div>}

          {isGovtScheme && (
            <div style={govtBox}>
              <label style={label}>Select Scheme *</label>
              <select name="selectedScheme" value={formData.selectedScheme || ""} onChange={handleChange} style={input}>
                <option value="">-- Choose a Scheme --</option>
                {GOVT_SCHEMES.map(g => <option key={g.key} value={g.key}>{g.label}</option>)}
              </select>
              {formData.selectedScheme && (
                <div style={schemeInfo}>
                  {GOVT_SCHEMES.find(g => g.key === formData.selectedScheme)?.desc}
                </div>
              )}
            </div>
          )}

          <div style={field}>
            <label style={label}>Account Number *</label>
            <input 
              name="accountNumber" 
              value={formData.accountNumber} 
              onChange={handleChange} 
              placeholder="e.g. 1234567890" 
              style={input} 
            />
          </div>

          <div style={field}>
            <label style={label}>Preferred Contact Method</label>
            <select name="contactMethod" value={formData.contactMethod} onChange={handleChange} style={input}>
              <option>Email</option>
              <option>SMS</option>
              <option>Phone Call</option>
            </select>
          </div>

          <div style={field}>
            <label style={label}>Additional Remarks (Optional)</label>
            <textarea 
              name="remarks" 
              value={formData.remarks} 
              onChange={handleChange} 
              placeholder="Any specific instructions..." 
              style={{ ...input, height: "80px", resize: "none" }} 
            />
          </div>

          <div style={actions}>
            <button type="button" onClick={onClose} style={cancelBtn}>Cancel</button>
            <button type="submit" style={submitBtn}>Submit Request</button>
          </div>
        </form>
      </div>
    </div>
  );
}

const overlay = {
  position: "fixed", top: 0, left: 0, right: 0, bottom: 0,
  background: "rgba(0,0,0,0.5)", display: "flex", justifyContent: "center",
  alignItems: "center", zIndex: 2000,
};

const modal = {
  width: "450px", background: "#fff", borderRadius: "12px",
  padding: "24px", boxShadow: "0 20px 25px -5px rgba(0,0,0,0.1)",
};

const header = {
  display: "flex", justifyContent: "space-between", alignItems: "center",
  marginBottom: "20px", paddingBottom: "12px", borderBottom: "1px solid #f3f4f6",
};

const closeBtn = { background: "none", border: "none", fontSize: "18px", cursor: "pointer", color: "#9ca3af" };
const form = { display: "flex", flexDirection: "column", gap: "16px" };
const desc = { fontSize: "13px", color: "#6b7280", margin: "0 0 10px" };
const field = { display: "flex", flexDirection: "column", gap: "6px" };
const label = { fontSize: "12px", fontWeight: 600, color: "#374151" };
const input = { padding: "10px", borderRadius: "6px", border: "1px solid #d1d5db", fontSize: "14px", outline: "none" };
const errorBox = { padding: "8px", background: "#fef2f2", color: "#b91c1c", fontSize: "12px", borderRadius: "4px" };
const govtBox = { display: "flex", flexDirection: "column", gap: "8px", padding: "12px", background: "#f9fafb", borderRadius: "8px", border: "1px solid #e5e7eb" };
const schemeInfo = { fontSize: "12px", color: "#1e40af", background: "#eff6ff", padding: "8px", borderRadius: "4px", lineHeight: "1.4" };

const actions = { display: "flex", gap: "12px", marginTop: "10px" };
const cancelBtn = { flex: 1, padding: "10px", borderRadius: "6px", border: "1px solid #d1d5db", background: "#fff", cursor: "pointer", fontSize: "14px" };
const submitBtn = { flex: 1, padding: "10px", borderRadius: "6px", border: "none", background: "#0a2540", color: "#fff", cursor: "pointer", fontSize: "14px", fontWeight: 600 };

export default ServiceRequestForm;
