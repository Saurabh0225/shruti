import React, { useState } from "react";



const PRODUCTS = [
  {
    key:   "CASA",
    label: "CASA Account",
    icon:  "🏦",
    desc:  "Savings or Current account for daily banking",
  },
  {
    key:   "Loan",
    label: "Loan",
    icon:  "💳",
    desc:  "Home, car, personal or education loan",
  },
  {
    key:   "TD",
    label: "Fixed Deposit",
    icon:  "📈",
    desc:  "Lump-sum deposit at a fixed interest rate",
  },
  {
    key:   "RD",
    label: "Recurring Deposit",
    icon:  "🔄",
    desc:  "Monthly installment savings with fixed returns",
  },
];

const CASA_TYPES = [
  {
    key:  "Savings",
    icon: "💰",
    desc: "For individuals — earns interest",
  },
  {
    key:  "Current",
    icon: "🏢",
    desc: "For businesses — no transaction limit",
  },
];

function AccountType({ setAccountType, next }) {
  const [product,   setProduct]   = useState("");
  const [casaType,  setCasaType]  = useState("");
  const [error,     setError]     = useState("");

  
  const handleSelectProduct = (key) => {
    setProduct(key);
    setCasaType("");   
    setError("");
  };

  const handleSelectCasa = (type) => {
    setCasaType(type);
    setError("");
  };

  const handleNext = () => {
    if (!product) {
      setError("Please select a product to continue.");
      return;
    }
    if (product === "CASA" && !casaType) {
      setError("Please select a CASA account type.");
      return;
    }

    
    
    
    setAccountType({
      product,
      type: product === "CASA" ? casaType : null,
    });

    next();
  };

  
  const handleKeyDown = (e) => {
    if (e.key === "Enter") handleNext();
  };

  
  return (
    <div style={s.wrapper}>
      <div style={s.card}>

        {}
        <div style={s.header}>
          <div style={s.headerIcon}>🏛️</div>
          <div>
            <h2 style={s.title}>Select Product</h2>
            <p style={s.subtitle}>
              Choose the type of account or service you want to open
            </p>
          </div>
        </div>

        {}
        <div style={s.sectionLabel}>Product Type</div>
        <div style={s.productGrid}>
          {PRODUCTS.map((p) => (
            <button
              key={p.key}
              onClick={() => handleSelectProduct(p.key)}
              onKeyDown={handleKeyDown}
              style={{
                ...s.productCard,
                border:     product === p.key
                  ? "2px solid #0a2540"
                  : "1px solid #e5e7eb",
                background: product === p.key ? "#f0f4ff" : "#fff",
                boxShadow:  product === p.key
                  ? "0 0 0 3px rgba(10,37,64,0.08)"
                  : "none",
              }}
            >
              {}
              {product === p.key && (
                <div style={s.selectedTick}>✓</div>
              )}

              <div style={s.productIcon}>{p.icon}</div>
              <div style={s.productLabel}>{p.label}</div>
              <div style={s.productDesc}>{p.desc}</div>
            </button>
          ))}
        </div>

        {}
        {product === "CASA" && (
          <div style={s.casaSection}>
            <div style={s.sectionLabel}>Account Sub-Type</div>
            <div style={s.casaGrid}>
              {CASA_TYPES.map((t) => (
                <button
                  key={t.key}
                  onClick={() => handleSelectCasa(t.key)}
                  style={{
                    ...s.casaCard,
                    border:     casaType === t.key
                      ? "2px solid #1a73e8"
                      : "1px solid #e5e7eb",
                    background: casaType === t.key ? "#e8f0fe" : "#f9fafb",
                  }}
                >
                  {casaType === t.key && (
                    <div style={{ ...s.selectedTick, background: "#1a73e8" }}>✓</div>
                  )}
                  <div style={s.casaIcon}>{t.icon}</div>
                  <div style={s.casaLabel}>{t.key}</div>
                  <div style={s.casaDesc}>{t.desc}</div>
                </button>
              ))}
            </div>
          </div>
        )}

        {}
        {error && (
          <div style={s.errorBox}>
            ⚠ {error}
          </div>
        )}

        {}
        {product && (
          <div style={s.summaryPill}>
            Selected:{" "}
            <strong>
              {product === "CASA"
                ? casaType
                  ? `CASA — ${casaType}`
                  : "CASA (choose sub-type)"
                : PRODUCTS.find((p) => p.key === product)?.label}
            </strong>
          </div>
        )}

        {}
        <button
          onClick={handleNext}
          style={{
            ...s.continueBtn,
            opacity: product ? 1 : 0.5,
            cursor:  product ? "pointer" : "not-allowed",
          }}
        >
          Continue →
        </button>

      </div>
    </div>
  );
}


const s = {
  wrapper: {
    display:         "flex",
    justifyContent:  "center",
    padding:         "8px 0",
  },
  card: {
    width:        "100%",
    maxWidth:     "640px",
    background:   "#fff",
    borderRadius: "12px",
    padding:      "28px 32px",
    border:       "1px solid #e5e7eb",
    boxShadow:    "0 1px 4px rgba(0,0,0,0.06)",
  },

  
  header: {
    display:      "flex",
    alignItems:   "center",
    gap:          "14px",
    marginBottom: "24px",
    paddingBottom:"16px",
    borderBottom: "1px solid #f3f4f6",
  },
  headerIcon: {
    fontSize:       "28px",
    width:          "48px",
    height:         "48px",
    background:     "#f0f4ff",
    borderRadius:   "10px",
    display:        "flex",
    alignItems:     "center",
    justifyContent: "center",
    flexShrink:     0,
  },
  title: {
    fontSize:   "17px",
    fontWeight: 600,
    color:      "#0a2540",
    margin:     0,
  },
  subtitle: {
    fontSize:  "13px",
    color:     "#6b7280",
    margin:    "3px 0 0",
  },

  sectionLabel: {
    fontSize:      "11px",
    fontWeight:    600,
    letterSpacing: "0.08em",
    color:         "#6b7280",
    textTransform: "uppercase",
    marginBottom:  "12px",
  },

  
  productGrid: {
    display:             "grid",
    gridTemplateColumns: "1fr 1fr",
    gap:                 "12px",
    marginBottom:        "20px",
  },
  productCard: {
    position:     "relative",
    padding:      "16px",
    borderRadius: "10px",
    textAlign:    "left",
    cursor:       "pointer",
    transition:   "all 0.15s",
  },
  selectedTick: {
    position:       "absolute",
    top:            "10px",
    right:          "10px",
    width:          "20px",
    height:         "20px",
    background:     "#0a2540",
    borderRadius:   "50%",
    color:          "#fff",
    fontSize:       "11px",
    display:        "flex",
    alignItems:     "center",
    justifyContent: "center",
    fontWeight:     700,
  },
  productIcon: {
    fontSize:     "22px",
    marginBottom: "8px",
  },
  productLabel: {
    fontSize:     "14px",
    fontWeight:   600,
    color:        "#0a2540",
    marginBottom: "4px",
  },
  productDesc: {
    fontSize:   "12px",
    color:      "#6b7280",
    lineHeight: "1.4",
  },

  
  casaSection: {
    marginBottom:  "20px",
    padding:       "16px",
    background:    "#f9fafb",
    borderRadius:  "8px",
    border:        "1px solid #f3f4f6",
  },
  casaGrid: {
    display:             "grid",
    gridTemplateColumns: "1fr 1fr",
    gap:                 "10px",
  },
  casaCard: {
    position:     "relative",
    padding:      "14px",
    borderRadius: "8px",
    textAlign:    "left",
    cursor:       "pointer",
    transition:   "all 0.15s",
  },
  casaIcon: {
    fontSize:     "18px",
    marginBottom: "6px",
  },
  casaLabel: {
    fontSize:     "13px",
    fontWeight:   600,
    color:        "#0a2540",
    marginBottom: "3px",
  },
  casaDesc: {
    fontSize: "11px",
    color:    "#6b7280",
  },

  
  errorBox: {
    background:   "#fef2f2",
    border:       "1px solid #fca5a5",
    borderRadius: "6px",
    padding:      "10px 14px",
    fontSize:     "13px",
    color:        "#dc2626",
    marginBottom: "16px",
  },

  
  summaryPill: {
    fontSize:     "13px",
    color:        "#374151",
    background:   "#f3f4f6",
    borderRadius: "6px",
    padding:      "8px 14px",
    marginBottom: "16px",
  },

  
  continueBtn: {
    width:        "100%",
    padding:      "13px",
    background:   "#0a2540",
    color:        "#fff",
    border:       "none",
    borderRadius: "8px",
    fontSize:     "14px",
    fontWeight:   600,
    letterSpacing:"0.02em",
    transition:   "opacity 0.15s",
  },
};

export default AccountType;
