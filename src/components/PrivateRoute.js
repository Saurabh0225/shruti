import React from "react";


function PrivateRoute({ children, allowedRoles = [], onRedirect }) {

  const token = localStorage.getItem("token");
  const role  = localStorage.getItem("role");

  
  if (!token) {
    
    setTimeout(() => { if (onRedirect) onRedirect("login"); }, 0);
    return <RedirectingScreen message="Redirecting to login..." />;
  }

  
  if (allowedRoles.length > 0 && !allowedRoles.includes(role)) {
    return (
      <div style={container}>
        <div style={card}>
          <div style={iconWrap}>🚫</div>
          <h3 style={heading}>Access Denied</h3>
          <p style={message}>
            Your role <RoleBadge role={role} /> does not have permission to view this page.
          </p>
          <div style={btnRow}>
            <button style={btnPrimary} onClick={() => { if (onRedirect) onRedirect("dashboard"); }}>
              ← Go to Dashboard
            </button>
          </div>
          <p style={hint}>
            {role === "Executive" && "Contact your Manager or Admin if you need access."}
            {role === "Manager"   && "Contact your Admin if you need elevated access."}
          </p>
        </div>
      </div>
    );
  }

  
  return children;
}


const RedirectingScreen = ({ message }) => (
  <div style={{ display: "flex", justifyContent: "center", alignItems: "center", height: "100vh", background: "#f1f5f9", flexDirection: "column", gap: "12px" }}>
    <div style={{ fontSize: "32px" }}>🔐</div>
    <p style={{ color: "#64748b", fontSize: "14px" }}>{message}</p>
  </div>
);

const RoleBadge = ({ role }) => (
  <strong style={{
    display: "inline-block",
    background: role === "Admin" ? "#fef08a" : role === "Manager" ? "#bae6fd" : "#bbf7d0",
    color:      role === "Admin" ? "#713f12" : role === "Manager" ? "#0c4a6e" : "#14532d",
    padding: "1px 10px", borderRadius: "20px", fontSize: "12px", margin: "0 4px"
  }}>{role}</strong>
);




export function getCurrentUser() {
  return {
    token : localStorage.getItem("token"),
    role  : localStorage.getItem("role"),
    name  : localStorage.getItem("name")
  };
}


export function hasRole(role) {
  return localStorage.getItem("role") === role;
}


export function hasAnyRole(roles = []) {
  return roles.includes(localStorage.getItem("role"));
}


export function logout() {
  localStorage.removeItem("token");
  localStorage.removeItem("role");
  localStorage.removeItem("name");
}


export function isLoggedIn() {
  return !!localStorage.getItem("token");
}


const container = { display: "flex", justifyContent: "center", alignItems: "center", minHeight: "100vh", background: "#f1f5f9", fontFamily: "'Segoe UI', sans-serif" };
const card      = { background: "#fff", padding: "50px 44px", borderRadius: "20px", boxShadow: "0 8px 30px rgba(0,0,0,0.1)", textAlign: "center", maxWidth: "400px", width: "100%" };
const iconWrap  = { fontSize: "56px", marginBottom: "16px" };
const heading   = { color: "#dc2626", fontSize: "22px", fontWeight: "800", marginBottom: "12px" };
const message   = { color: "#475569", fontSize: "14px", lineHeight: "1.7", marginBottom: "28px" };
const btnRow    = { display: "flex", justifyContent: "center" };
const btnPrimary= { padding: "12px 28px", background: "#003366", color: "#fff", border: "none", borderRadius: "10px", cursor: "pointer", fontSize: "14px", fontWeight: "700" };
const hint      = { color: "#94a3b8", fontSize: "12px", marginTop: "20px" };

export default PrivateRoute;
