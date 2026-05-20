import React, { useState } from "react";



const RELATIONS = [
  "Spouse", "Father", "Mother", "Son", "Daughter",
  "Brother", "Sister", "Grandfather", "Grandmother",
  "Uncle", "Aunt", "Friend", "Other",
];

function Nominee({ data, setApplicants, currentIndex, next }) {
  const [nomIndex, setNomIndex] = useState(0);

  const current = data[currentIndex] || {};
  const nominees = current.nominees || [{}];
  const nominee = nominees[nomIndex] || {};

  const update = (field, value) => {
    setApplicants((prev) => {
      const updated = [...prev];
      const curNoms = [...(updated[currentIndex]?.nominees || [{}])];
      curNoms[nomIndex] = { ...curNoms[nomIndex], [field]: value };
      updated[currentIndex] = {
        ...updated[currentIndex],
        nominees: curNoms,
      };
      return updated;
    });
  };

  const addNominee = () => {
    if (nominees.length < 3) {
      setApplicants((prev) => {
        const updated = [...prev];
        const curNoms = [...(updated[currentIndex]?.nominees || [{}])];
        curNoms.push({});
        updated[currentIndex] = { ...updated[currentIndex], nominees: curNoms };
        return updated;
      });
      setNomIndex(nominees.length);
    }
  };

  
  const isMinor = () => {
    if (!nominee.dob) return false;
    const diff = Date.now() - new Date(nominee.dob).getTime();
    return diff / (1000 * 60 * 60 * 24 * 365.25) < 18;
  };

  const handleNext = () => {
    
    if (!nominee.name || !nominee.relation || !nominee.contact) {
      alert("Please fill Name, Relation and Contact for Nominee " + (nomIndex + 1));
      return;
    }
    if (!/^\d{10}$/.test(nominee.contact)) {
      alert("Contact must be a valid 10-digit mobile number for Nominee " + (nomIndex + 1));
      return;
    }
    if (isMinor() && !nominee.guardianName) {
      alert("Please provide guardian details for minor Nominee " + (nomIndex + 1));
      return;
    }

    
    if (nominees.length > 1) {
      const totalShare = nominees.reduce((acc, curr) => acc + (parseFloat(curr.share) || 0), 0);
      if (totalShare !== 100) {
        alert("Total share percentage across all nominees must equal exactly 100%. Currently it is " + totalShare + "%.");
        return;
      }
    } else {
      
      update("share", "100");
    }

    next();
  };

  return (
    <div style={s.wrapper}>
      <div style={s.card}>

        {}
        <div style={s.header}>
          <div style={s.headerIcon}>👤</div>
          <div>
            <h2 style={s.title}>Nominee Details</h2>
            <p style={s.subtitle}>
              The nominee will receive the account balance in case of an unfortunate event
            </p>
          </div>
        </div>

        {}
        <div style={s.tabRow}>
          {nominees.map((_, index) => (
            <button
              key={index}
              onClick={() => setNomIndex(index)}
              style={{
                ...s.tab,
                background:  nomIndex === index ? "#0a2540" : "#f3f4f6",
                color:       nomIndex === index ? "#fff"    : "#374151",
                borderColor: nomIndex === index ? "#0a2540" : "#e5e7eb",
              }}
            >
              Nominee {index + 1}
            </button>
          ))}
          {nominees.length < 3 && (
            <button onClick={addNominee} style={s.addTab}>
              + Add Nominee
            </button>
          )}
        </div>

        {}
        <div style={sectionTitle}>Nominee Information</div>
        <div style={grid}>

          <Field label="Full Name *">
            <input
              value={nominee.name || ""}
              onChange={(e) => update("name", e.target.value)}
              placeholder="Nominee full name"
              style={inp}
            />
          </Field>

          <Field label="Relationship *">
            <select
              value={nominee.relation || ""}
              onChange={(e) => update("relation", e.target.value)}
              style={inp}
            >
              <option value="">Select relation</option>
              {RELATIONS.map((r) => (
                <option key={r}>{r}</option>
              ))}
            </select>
          </Field>

          <Field label="Date of Birth">
            <input
              type="date"
              value={nominee.dob || ""}
              onChange={(e) => update("dob", e.target.value)}
              style={inp}
            />
          </Field>

          <Field label="Contact Number *">
            <input
              value={nominee.contact || ""}
              onChange={(e) => update("contact", e.target.value)}
              placeholder="10-digit mobile"
              maxLength={10}
              style={inp}
            />
          </Field>

          <Field label="Percentage Share (%)">
            <input
              type="number"
              value={nominee.share || ""}
              onChange={(e) => update("share", e.target.value)}
              placeholder="e.g. 100"
              min="1"
              max="100"
              style={inp}
            />
          </Field>

          <Field label="Aadhaar (optional)">
            <input
              value={nominee.aadhaar || ""}
              onChange={(e) => update("aadhaar", e.target.value)}
              placeholder="12-digit Aadhaar"
              maxLength={12}
              style={inp}
            />
          </Field>

          <div style={{ gridColumn: "1 / -1", ...sectionTitle, marginTop: "10px", borderBottom: "none" }}>Nominee Address</div>

          <Field label="Flat / House No. / Building *">
            <input value={nominee.nomFlat || ""} onChange={(e) => update("nomFlat", e.target.value)} placeholder="Apt/Building" style={inp} />
          </Field>
          <Field label="Street / Road / Area *">
            <input value={nominee.nomStreet || ""} onChange={(e) => update("nomStreet", e.target.value)} placeholder="Street Name" style={inp} />
          </Field>
          <Field label="City / Village *">
            <input value={nominee.nomCity || ""} onChange={(e) => update("nomCity", e.target.value)} placeholder="City Name" style={inp} />
          </Field>
          <Field label="State *">
            <select value={nominee.nomState || ""} onChange={(e) => update("nomState", e.target.value)} style={inp}>
              <option value="">Select State</option>
              <option>Maharashtra</option>
              <option>Delhi</option>
              <option>Karnataka</option>
              <option>Tamil Nadu</option>
              <option>Other</option>
            </select>
          </Field>
          <Field label="PIN Code *">
            <input value={nominee.nomPincode || ""} onChange={(e) => update("nomPincode", e.target.value)} placeholder="6-digit PIN" maxLength={6} style={inp} />
          </Field>

        </div>

        {}
        {isMinor() && (
          <div style={s.guardianBox}>
            <div style={{ ...sectionTitle, color: "#92400e" }}>
              ⚠ Minor Nominee — Guardian Details Required
            </div>
            <div style={grid}>
              <Field label="Guardian Name *">
                <input
                  value={nominee.guardianName || ""}
                  onChange={(e) => update("guardianName", e.target.value)}
                  placeholder="Guardian full name"
                  style={inp}
                />
              </Field>
              <Field label="Guardian Relation">
                <select
                  value={nominee.guardianRelation || ""}
                  onChange={(e) => update("guardianRelation", e.target.value)}
                  style={inp}
                >
                  <option value="">Select</option>
                  {RELATIONS.map((r) => <option key={r}>{r}</option>)}
                </select>
              </Field>
              <Field label="Guardian Contact">
                <input
                  value={nominee.guardianContact || ""}
                  onChange={(e) => update("guardianContact", e.target.value)}
                  placeholder="10-digit mobile"
                  maxLength={10}
                  style={inp}
                />
              </Field>
            </div>
          </div>
        )}

        {}
        <div style={s.infoBox}>
          <strong>Note:</strong> You can add up to 3 nominees. The total share percentage
          across all nominees must equal 100%.
        </div>

        <button onClick={handleNext} style={s.btn}>
          Continue →
        </button>

      </div>
    </div>
  );
}

const Field = ({ label, children }) => (
  <div>
    <label style={labelStyle}>{label}</label>
    {children}
  </div>
);

const inp = {
  width: "100%", padding: "9px 12px", border: "1px solid #d1d5db",
  borderRadius: "6px", fontSize: "13px", color: "#111827",
  background: "#fff", outline: "none", boxSizing: "border-box",
};
const sectionTitle = {
  fontSize: "11px", fontWeight: 600, letterSpacing: "0.08em",
  color: "#6b7280", textTransform: "uppercase",
  marginBottom: "12px", paddingBottom: "8px", borderBottom: "1px solid #f3f4f6",
};
const grid        = { display: "grid", gridTemplateColumns: "1fr 1fr", gap: "16px", marginBottom: "20px" };
const labelStyle  = { display: "block", fontSize: "12px", fontWeight: 500, marginBottom: "5px", color: "#374151" };

const s = {
  wrapper: { display: "flex", justifyContent: "center", padding: "8px 0" },
  card: {
    width: "100%", maxWidth: "700px", background: "#fff",
    borderRadius: "12px", padding: "28px 32px",
    border: "1px solid #e5e7eb", boxShadow: "0 1px 4px rgba(0,0,0,0.06)",
  },
  header: {
    display: "flex", alignItems: "center", gap: "14px",
    marginBottom: "24px", paddingBottom: "16px", borderBottom: "1px solid #f3f4f6",
  },
  headerIcon: {
    fontSize: "26px", width: "48px", height: "48px", background: "#f0f4ff",
    borderRadius: "10px", display: "flex", alignItems: "center",
    justifyContent: "center", flexShrink: 0,
  },
  title:    { fontSize: "17px", fontWeight: 600, color: "#0a2540", margin: 0 },
  subtitle: { fontSize: "13px", color: "#6b7280", margin: "3px 0 0" },
  tabRow: { display: "flex", gap: "8px", marginBottom: "20px", flexWrap: "wrap" },
  tab: { padding: "7px 16px", borderRadius: "20px", border: "1px solid", fontSize: "12px", fontWeight: 500, cursor: "pointer", transition: "all 0.15s" },
  addTab: { padding: "7px 16px", borderRadius: "20px", border: "1px solid #1a73e8", fontSize: "12px", fontWeight: 500, color: "#1a73e8", background: "transparent", cursor: "pointer" },
  guardianBox: {
    background: "#fffbeb", border: "1px solid #fde68a",
    borderRadius: "8px", padding: "16px", marginBottom: "20px",
  },
  infoBox: {
    background: "#f0f9ff", border: "1px solid #bae6fd", borderRadius: "8px",
    padding: "12px 14px", fontSize: "12px", color: "#374151",
    marginBottom: "20px", lineHeight: "1.6",
  },
  btn: {
    width: "100%", padding: "13px", background: "#0a2540", color: "#fff",
    border: "none", borderRadius: "8px", fontSize: "14px", fontWeight: 600,
    cursor: "pointer", letterSpacing: "0.02em",
  },
};

export default Nominee;
