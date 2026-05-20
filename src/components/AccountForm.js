import React, { useState } from "react";



function AccountForm({
  accountType,
  applicants,
  setApplicants,
  currentIndex,
  setCurrentIndex,
  next,
}) {
  const [errors, setErrors] = useState({});

  const data = applicants[currentIndex] || {};

  
  const update = (key, value) => {
    setApplicants((prev) => {
      const updated = [...prev];
      updated[currentIndex] = { ...updated[currentIndex], [key]: value };
      return updated;
    });
    
    if (errors[key]) setErrors((e) => ({ ...e, [key]: false }));
  };

  const handleChange = (e) => {
    let value = e.target.value;
    
    
    if (e.target.name === "pan") value = value.toUpperCase();
    update(e.target.name, value);
  };

  const handleCheckbox = (e) => {
    const { name, checked } = e.target;
    
    setApplicants((prev) => {
      const updated = [...prev];
      updated[currentIndex] = {
        ...updated[currentIndex],
        services: {
          ...(updated[currentIndex]?.services || {}),
          [name]: checked,
        },
      };
      return updated;
    });
  };

  const handleFile = (e) => {
    const file = e.target.files[0];
    if (!file) return;
    
    
    const preview = URL.createObjectURL(file);
    setApplicants((prev) => {
      const updated = [...prev];
      updated[currentIndex] = {
        ...updated[currentIndex],
        [e.target.name]:            file,
        [`${e.target.name}Preview`]: preview,
      };
      return updated;
    });
  };

  
  const validate = () => {
    const required = [
      "firstName", "surname", "pan", "mobile",
      "aadhaar", "customerType", "branch", "dob",
    ];
    const newErrors = {};
    required.forEach((key) => {
      if (!data[key] || data[key].toString().trim() === "") {
        newErrors[key] = true;
      }
    });

    
    if (data.pan && !/^[A-Z]{5}[0-9]{4}[A-Z]{1}$/.test(data.pan)) {
      newErrors.pan = true;
    }
    
    if (data.mobile && !/^\d{10}$/.test(data.mobile)) {
      newErrors.mobile = true;
    }
    
    if (data.aadhaar && !/^\d{12}$/.test(data.aadhaar.replace(/\D/g, ''))) {
      newErrors.aadhaar = true;
    }

    setErrors(newErrors);
    return Object.keys(newErrors).length === 0;
  };

  const handleNext = () => {
    if (!validate()) return;
    next();
  };

  
  const addApplicant = () => {
    setApplicants((prev) => [...prev, {}]);
    setCurrentIndex(applicants.length);
  };

  const svc = data.services || {};

  
  return (
    <div style={s.wrapper}>
      <div style={s.card}>

        {}
        <div style={s.cardHeader}>
          <h2 style={s.cardTitle}>Customer Information</h2>
          <span style={s.accountTypeBadge}>
            {accountType?.product} — {accountType?.type}
          </span>
        </div>

        {}
        <div style={s.tabRow}>
          {applicants.map((_, index) => (
            <button
              key={index}
              onClick={() => setCurrentIndex(index)}
              style={{
                ...s.tab,
                background:  currentIndex === index ? "#0a2540" : "#f3f4f6",
                color:       currentIndex === index ? "#fff"    : "#374151",
                borderColor: currentIndex === index ? "#0a2540" : "#e5e7eb",
              }}
            >
              Applicant {index + 1}
            </button>
          ))}
          <button onClick={addApplicant} style={s.addTab}>
            + Add Applicant
          </button>
        </div>

        {}
        <Section title="Account Information">
          <Field label="Customer Type *" error={errors.customerType}>
            <select
              name="customerType"
              value={data.customerType || ""}
              onChange={handleChange}
              style={fieldStyle(errors.customerType)}
            >
              <option value="">Select type</option>
              <option>Individual</option>
              <option>Joint</option>
            </select>
          </Field>

          <Field label="Branch *" error={errors.branch}>
            <select
              name="branch"
              value={data.branch || ""}
              onChange={handleChange}
              style={fieldStyle(errors.branch)}
            >
              <option value="">Select branch</option>
              <option>Mumbai</option>
              <option>Pune</option>
              <option>Delhi</option>
              <option>Chennai</option>
              <option>Bangalore</option>
            </select>
          </Field>

          <Field label="Currency">
            <select
              name="currency"
              value={data.currency || "INR"}
              onChange={handleChange}
              style={fieldStyle(false)}
            >
              <option>INR</option>
              <option>USD</option>
              <option>EUR</option>
            </select>
          </Field>

          <Field label="Mode of Operation">
            <select
              name="operationMode"
              value={data.operationMode || ""}
              onChange={handleChange}
              style={fieldStyle(false)}
            >
              <option value="">Select mode</option>
              <option>Single</option>
              <option>Joint</option>
              <option>Either or Survivor</option>
            </select>
          </Field>
        </Section>

        {}
        <Section title="Personal Details">
          <Field label="Surname *" error={errors.surname}>
            <input
              name="surname"
              value={data.surname || ""}
              onChange={handleChange}
              placeholder="Last name"
              style={fieldStyle(errors.surname)}
            />
          </Field>

          <Field label="First Name *" error={errors.firstName}>
            <input
              name="firstName"
              value={data.firstName || ""}
              onChange={handleChange}
              placeholder="First name"
              style={fieldStyle(errors.firstName)}
            />
          </Field>

          <Field label="Middle Name">
            <input
              name="middleName"
              value={data.middleName || ""}
              onChange={handleChange}
              placeholder="Middle name (optional)"
              style={fieldStyle(false)}
            />
          </Field>

          <Field label="Date of Birth *" error={errors.dob}>
            <input
              type="date"
              name="dob"
              value={data.dob || ""}
              onChange={handleChange}
              style={fieldStyle(errors.dob)}
            />
          </Field>

          <Field label="Mobile *" error={errors.mobile}>
            <input
              name="mobile"
              value={data.mobile || ""}
              onChange={handleChange}
              placeholder="10-digit mobile number"
              maxLength={10}
              style={fieldStyle(errors.mobile)}
            />
          </Field>

          <Field label="Email">
            <input
              name="email"
              type="email"
              value={data.email || ""}
              onChange={handleChange}
              placeholder="email@example.com"
              style={fieldStyle(false)}
            />
          </Field>

          {}
          <div style={{ gridColumn: "1 / -1" }}>
            <label style={s.radioLabel}>Gender</label>
            <div style={s.radioGroup}>
              {["Male", "Female", "Other"].map((g) => (
                <label key={g} style={s.radioItem}>
                  <input
                    type="radio"
                    name="gender"
                    value={g}
                    checked={data.gender === g}
                    onChange={handleChange}
                  />
                  {g}
                </label>
              ))}
            </div>
          </div>

          <Field label="Marital Status">
            <select
              name="maritalStatus"
              value={data.maritalStatus || ""}
              onChange={handleChange}
              style={fieldStyle(false)}
            >
              <option value="">Select status</option>
              <option>Single</option>
              <option>Married</option>
              <option>Divorced</option>
              <option>Widowed</option>
            </select>
          </Field>
        </Section>

        {}
        <Section title="Communication Address">
          <Field label="Flat / House No. / Building *">
            <input name="commFlat" value={data.commFlat || ""} onChange={handleChange} placeholder="Apt/Building" style={fieldStyle(false)} />
          </Field>
          <Field label="Street / Road / Area *">
            <input name="commStreet" value={data.commStreet || ""} onChange={handleChange} placeholder="Street Name" style={fieldStyle(false)} />
          </Field>
          <Field label="Landmark">
            <input name="commLandmark" value={data.commLandmark || ""} onChange={handleChange} placeholder="Nearby landmark" style={fieldStyle(false)} />
          </Field>
          <Field label="City / Village *">
            <input name="commCity" value={data.commCity || ""} onChange={handleChange} placeholder="City Name" style={fieldStyle(false)} />
          </Field>
          <Field label="District *">
            <input name="commDistrict" value={data.commDistrict || ""} onChange={handleChange} placeholder="District" style={fieldStyle(false)} />
          </Field>
          <Field label="State *">
            <select name="commState" value={data.commState || ""} onChange={handleChange} style={fieldStyle(false)}>
              <option value="">Select State</option>
              <option>Maharashtra</option>
              <option>Delhi</option>
              <option>Karnataka</option>
              <option>Tamil Nadu</option>
              <option>Other</option>
            </select>
          </Field>
          <Field label="PIN Code *">
            <input name="commPincode" value={data.commPincode || ""} onChange={handleChange} placeholder="6-digit PIN" maxLength={6} style={fieldStyle(false)} />
          </Field>
        </Section>

        <Section title="Permanent Address">
          <div style={{ gridColumn: "1 / -1", marginBottom: "10px" }}>
            <label style={s.checkItem}>
              <input type="checkbox" checked={data.sameAddress || false} onChange={(e) => update("sameAddress", e.target.checked)} style={{ accentColor: "#0a2540" }} />
              Same as Communication Address
            </label>
          </div>
          {!data.sameAddress && (
            <>
              <Field label="Flat / House No. / Building *">
                <input name="permFlat" value={data.permFlat || ""} onChange={handleChange} placeholder="Apt/Building" style={fieldStyle(false)} />
              </Field>
              <Field label="Street / Road / Area *">
                <input name="permStreet" value={data.permStreet || ""} onChange={handleChange} placeholder="Street Name" style={fieldStyle(false)} />
              </Field>
              <Field label="City / Village *">
                <input name="permCity" value={data.permCity || ""} onChange={handleChange} placeholder="City Name" style={fieldStyle(false)} />
              </Field>
              <Field label="District *">
                <input name="permDistrict" value={data.permDistrict || ""} onChange={handleChange} placeholder="District" style={fieldStyle(false)} />
              </Field>
              <Field label="State *">
                <select name="permState" value={data.permState || ""} onChange={handleChange} style={fieldStyle(false)}>
                  <option value="">Select State</option>
                  <option>Maharashtra</option>
                  <option>Delhi</option>
                  <option>Karnataka</option>
                  <option>Tamil Nadu</option>
                  <option>Other</option>
                </select>
              </Field>
              <Field label="PIN Code *">
                <input name="permPincode" value={data.permPincode || ""} onChange={handleChange} placeholder="6-digit PIN" maxLength={6} style={fieldStyle(false)} />
              </Field>
            </>
          )}
        </Section>

        {}
        <Section title="Occupation & Income Profile">
          <Field label="Occupation Type *">
            <select name="occupation" value={data.occupation || ""} onChange={handleChange} style={fieldStyle(false)}>
              <option value="">Select</option>
              <option>Salaried</option>
              <option>Self-Employed / Business</option>
              <option>Student</option>
              <option>Housewife</option>
              <option>Retired</option>
            </select>
          </Field>
          <Field label="Source of Funds *">
            <select name="sourceOfFunds" value={data.sourceOfFunds || ""} onChange={handleChange} style={fieldStyle(false)}>
              <option value="">Select</option>
              <option>Salary</option>
              <option>Business Income</option>
              <option>Agriculture</option>
              <option>Investment/Rent</option>
            </select>
          </Field>
          <Field label="Gross Annual Income *">
            <select name="annualIncome" value={data.annualIncome || ""} onChange={handleChange} style={fieldStyle(false)}>
              <option value="">Select Range</option>
              <option>0 - 1 Lakh</option>
              <option>1 Lakh - 5 Lakhs</option>
              <option>5 Lakhs - 10 Lakhs</option>
              <option>10 Lakhs +</option>
            </select>
          </Field>
        </Section>

        {}
        <Section title="FATCA / CRS Declaration">
          <div style={{ gridColumn: "1 / -1" }}>
            <label style={s.radioLabel}>Are you a tax resident of any country other than India? *</label>
            <div style={s.radioGroup}>
              {["Yes", "No"].map((opt) => (
                <label key={opt} style={s.radioItem}>
                  <input type="radio" name="fatca" value={opt} checked={data.fatca === opt} onChange={handleChange} />
                  {opt}
                </label>
              ))}
            </div>
          </div>
          {data.fatca === "Yes" && (
            <>
              <Field label="Country of Tax Residence *">
                <input name="taxCountry" value={data.taxCountry || ""} onChange={handleChange} placeholder="e.g. USA" style={fieldStyle(false)} />
              </Field>
              <Field label="Tax Identification Number (TIN) *">
                <input name="tin" value={data.tin || ""} onChange={handleChange} placeholder="Enter TIN" style={fieldStyle(false)} />
              </Field>
            </>
          )}
        </Section>

        {}
        <Section title="KYC Details">
          <Field label="PAN *" error={errors.pan} hint="Format: ABCDE1234F">
            <input
              name="pan"
              value={data.pan || ""}
              onChange={handleChange}
              placeholder="ABCDE1234F"
              maxLength={10}
              style={{ ...fieldStyle(errors.pan), textTransform: "uppercase" }}
            />
          </Field>

          <Field label="Aadhaar *" error={errors.aadhaar} hint="12-digit number">
            <input
              name="aadhaar"
              type="password"
              value={data.aadhaar || ""}
              onChange={handleChange}
              placeholder="••••••••••••"
              maxLength={12}
              style={fieldStyle(errors.aadhaar)}
            />
          </Field>
        </Section>

        {}
        <Section title="Banking Services">
          <div style={{ gridColumn: "1 / -1" }}>
            <div style={s.checkboxGroup}>
              {[
                { name: "netBanking",    label: "Net Banking" },
                { name: "mobileBanking", label: "Mobile Banking" },
                { name: "smsAlerts",     label: "SMS Alerts" },
                { name: "debitCard",     label: "Debit Card" },
              ].map(({ name, label }) => (
                <label key={name} style={s.checkItem}>
                  <input
                    type="checkbox"
                    name={name}
                    checked={svc[name] || false}
                    onChange={handleCheckbox}
                    style={{ accentColor: "#0a2540" }}
                  />
                  {label}
                </label>
              ))}
            </div>
          </div>
        </Section>

        {}
        <Section title="Initial Funding">
          <Field label="Amount (₹)">
            <input
              type="number"
              name="amount"
              value={data.amount || ""}
              onChange={handleChange}
              placeholder="Enter amount"
              min="0"
              style={fieldStyle(false)}
            />
          </Field>

          <div>
            <label style={s.radioLabel}>Funding Mode</label>
            <div style={s.radioGroup}>
              {["Cash", "Cheque", "Transfer"].map((m) => (
                <label key={m} style={s.radioItem}>
                  <input
                    type="radio"
                    name="fundingMode"
                    value={m}
                    checked={data.fundingMode === m}
                    onChange={handleChange}
                  />
                  {m}
                </label>
              ))}
            </div>
          </div>
        </Section>

        {}
        <Section title="Photo & Signature">
          <FileUpload
            label="Customer Photo"
            name="photo"
            preview={data.photoPreview}
            onChange={handleFile}
          />
          <FileUpload
            label="Specimen Signature"
            name="signature"
            preview={data.signaturePreview}
            onChange={handleFile}
          />
        </Section>

        {}
        {Object.keys(errors).length > 0 && (
          <div style={s.errorBanner}>
            ⚠ Please fix the highlighted fields before continuing.
          </div>
        )}

        {}
        <button onClick={handleNext} style={s.submitBtn}>
          Save & Continue →
        </button>

      </div>
    </div>
  );
}



function Section({ title, children }) {
  return (
    <div style={s.section}>
      <div style={s.sectionTitle}>{title}</div>
      <div style={s.grid}>{children}</div>
    </div>
  );
}

function Field({ label, children, error, hint }) {
  return (
    <div>
      <label style={{ ...s.label, color: error ? "#dc2626" : "#374151" }}>
        {label}
      </label>
      {children}
      {hint && !error && <div style={s.hint}>{hint}</div>}
      {error && <div style={s.errorMsg}>This field is required or invalid</div>}
    </div>
  );
}

function FileUpload({ label, name, preview, onChange }) {
  return (
    <div>
      <label style={s.label}>{label}</label>
      <label style={s.uploadZone}>
        <input
          type="file"
          name={name}
          accept="image/*"
          onChange={onChange}
          style={{ display: "none" }}
        />
        <div style={s.uploadContent}>
          {preview ? (
            <img src={preview} style={s.previewImg} alt="preview" />
          ) : (
            <>
              <span style={{ fontSize: "20px" }}>📷</span>
              <span style={{ fontSize: "12px", color: "#6b7280" }}>Click to upload</span>
            </>
          )}
        </div>
      </label>
    </div>
  );
}


const fieldStyle = (hasError) => ({
  width:        "100%",
  padding:      "9px 12px",
  border:       `1px solid ${hasError ? "#dc2626" : "#d1d5db"}`,
  borderRadius: "6px",
  fontSize:     "13px",
  color:        "#111827",
  background:   hasError ? "#fef2f2" : "#fff",
  outline:      "none",
  boxSizing:    "border-box",
});

const s = {
  wrapper: {
    display:         "flex",
    justifyContent:  "center",
  },
  card: {
    width:        "100%",
    maxWidth:     "860px",
    background:   "#fff",
    borderRadius: "12px",
    padding:      "28px 32px",
    border:       "1px solid #e5e7eb",
    boxShadow:    "0 1px 4px rgba(0,0,0,0.06)",
  },
  cardHeader: {
    display:        "flex",
    alignItems:     "center",
    justifyContent: "space-between",
    marginBottom:   "20px",
    paddingBottom:  "16px",
    borderBottom:   "1px solid #f3f4f6",
  },
  cardTitle: {
    fontSize:   "17px",
    fontWeight: 600,
    color:      "#0a2540",
    margin:     0,
  },
  accountTypeBadge: {
    fontSize:     "12px",
    background:   "#e8f0fe",
    color:        "#1a73e8",
    padding:      "4px 12px",
    borderRadius: "12px",
    fontWeight:   500,
  },

  
  tabRow: {
    display:      "flex",
    gap:          "8px",
    marginBottom: "20px",
    flexWrap:     "wrap",
  },
  tab: {
    padding:      "7px 16px",
    borderRadius: "20px",
    border:       "1px solid",
    fontSize:     "12px",
    fontWeight:   500,
    cursor:       "pointer",
    transition:   "all 0.15s",
  },
  addTab: {
    padding:      "7px 16px",
    borderRadius: "20px",
    border:       "1px solid #1a73e8",
    fontSize:     "12px",
    fontWeight:   500,
    color:        "#1a73e8",
    background:   "transparent",
    cursor:       "pointer",
  },

  
  section: {
    marginBottom: "24px",
  },
  sectionTitle: {
    fontSize:      "11px",
    fontWeight:    600,
    letterSpacing: "0.08em",
    color:         "#6b7280",
    textTransform: "uppercase",
    marginBottom:  "12px",
    paddingBottom: "8px",
    borderBottom:  "1px solid #f3f4f6",
  },
  grid: {
    display:             "grid",
    gridTemplateColumns: "1fr 1fr",
    gap:                 "16px",
  },

  
  label: {
    display:      "block",
    fontSize:     "12px",
    fontWeight:   500,
    marginBottom: "5px",
    color:        "#374151",
  },
  hint: {
    fontSize:  "11px",
    color:     "#9ca3af",
    marginTop: "3px",
  },
  errorMsg: {
    fontSize:  "11px",
    color:     "#dc2626",
    marginTop: "3px",
  },
  errorBanner: {
    background:   "#fef2f2",
    border:       "1px solid #fca5a5",
    borderRadius: "6px",
    padding:      "10px 14px",
    fontSize:     "13px",
    color:        "#dc2626",
    marginBottom: "16px",
  },

  
  radioLabel: {
    display:      "block",
    fontSize:     "12px",
    fontWeight:   500,
    marginBottom: "8px",
    color:        "#374151",
  },
  radioGroup: {
    display:  "flex",
    gap:      "20px",
    flexWrap: "wrap",
  },
  radioItem: {
    display:    "flex",
    alignItems: "center",
    gap:        "6px",
    fontSize:   "13px",
    cursor:     "pointer",
    color:      "#374151",
  },
  checkboxGroup: {
    display:  "flex",
    gap:      "20px",
    flexWrap: "wrap",
  },
  checkItem: {
    display:    "flex",
    alignItems: "center",
    gap:        "7px",
    fontSize:   "13px",
    cursor:     "pointer",
    color:      "#374151",
  },

  
  uploadZone: {
    display:        "flex",
    alignItems:     "center",
    justifyContent: "center",
    border:         "1px dashed #d1d5db",
    borderRadius:   "8px",
    cursor:         "pointer",
    overflow:       "hidden",
    height:         "110px",
    background:     "#f9fafb",
    position:       "relative",
    transition:     "border-color 0.15s",
  },
  uploadPlaceholder: {
    textAlign: "center",
  },
  uploadIcon: {
    fontSize:     "22px",
    marginBottom: "4px",
  },
  uploadText: {
    fontSize:   "12px",
    fontWeight: 500,
    color:      "#374151",
  },
  uploadSub: {
    fontSize: "11px",
    color:    "#9ca3af",
    marginTop:"2px",
  },
  previewImg: {
    width:      "100%",
    height:     "100%",
    objectFit:  "cover",
  },
  uploadOverlay: {
    position:       "absolute",
    bottom:         0,
    left:           0,
    right:          0,
    background:     "rgba(10,37,64,0.7)",
    color:          "#fff",
    fontSize:       "11px",
    textAlign:      "center",
    padding:        "4px",
  },

  
  submitBtn: {
    width:        "100%",
    padding:      "13px",
    background:   "#0a2540",
    color:        "#fff",
    border:       "none",
    borderRadius: "8px",
    fontSize:     "14px",
    fontWeight:   600,
    cursor:       "pointer",
    marginTop:    "8px",
    letterSpacing:"0.02em",
  },
};

export default AccountForm;
