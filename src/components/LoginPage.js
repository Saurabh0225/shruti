import React, { useState } from "react";

const API_URL = process.env.REACT_APP_API_URL || "https://core-banking-system-1biy.onrender.com/api";

function LoginPage({ onLogin }) {

  const [userId, setUserId]     = useState("");
  const [password, setPassword] = useState("");
  const [loading, setLoading]   = useState(false);
  const [error, setError]       = useState("");

  const handleSubmit = async () => {
    if (!userId || !password) {
      setError("Please enter User ID and Password");
      return;
    }

    setLoading(true);
    setError("");

    try {
      const res = await fetch(`${API_URL}/auth/login`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ email: userId, password })
      });

      const data = await res.json();

      if (!res.ok) {
        setError(data.message || data.error || "Invalid credentials");
        setLoading(false);
        return;
      }

      localStorage.setItem("token", data.token);
      localStorage.setItem("role", data.user?.role || data.role || "Customer");
      localStorage.setItem("name", `${data.user?.first_name || ""} ${data.user?.last_name || ""}`.trim() || data.user?.email || "User");

      if (onLogin) onLogin(data);

    } catch (err) {
      setError("Server error. Please try again.");
    } finally {
      setLoading(false);
    }
  };

  const handleKeyDown = (e) => {
    if (e.key === "Enter") handleSubmit();
  };

  return (
    <div style={container}>
      <div style={card}>

        {}
        <div style={logoWrap}>
          <div style={logoCircle}>🏦</div>
          <h2 style={bankName}>Bank Account Opening</h2>
          <p style={bankSub}>Staff Portal — Please sign in to continue</p>
        </div>

        {}
        {error && <div style={errorBox}>{error}</div>}

        {}
        <div style={fieldGroup}>
          <label style={labelStyle}>User ID</label>
          <input
            style={input}
            type="text"
            placeholder="Enter your User ID"
            value={userId}
            onChange={(e) => setUserId(e.target.value)}
            onKeyDown={handleKeyDown}
          />
        </div>

        <div style={fieldGroup}>
          <label style={labelStyle}>Password</label>
          <input
            style={input}
            type="password"
            placeholder="Enter your password"
            value={password}
            onChange={(e) => setPassword(e.target.value)}
            onKeyDown={handleKeyDown}
          />
        </div>

        <button
          onClick={handleSubmit}
          style={loading ? { ...button, opacity: 0.7, cursor: "not-allowed" } : button}
          disabled={loading}
        >
          {loading ? "Signing in..." : "Sign In →"}
        </button>

      </div>
    </div>
  );
}


const container  = { display: "flex", justifyContent: "center", alignItems: "center", minHeight: "100vh", background: "#f0f4f8" };
const card       = { width: "400px", background: "#fff", padding: "40px", borderRadius: "14px", boxShadow: "0 8px 30px rgba(0,0,0,0.12)" };
const logoWrap   = { textAlign: "center", marginBottom: "28px" };
const logoCircle = { fontSize: "40px", marginBottom: "8px" };
const bankName   = { color: "#003366", marginBottom: "4px", fontSize: "20px" };
const bankSub    = { color: "#888", fontSize: "13px" };
const errorBox   = { background: "#fff0f0", border: "1px solid #f5c6cb", color: "#c0392b", padding: "10px 14px", borderRadius: "6px", marginBottom: "16px", fontSize: "13px" };
const fieldGroup = { marginBottom: "18px" };
const labelStyle = { display: "block", fontWeight: "600", marginBottom: "6px", fontSize: "13px", color: "#333" };
const input      = { width: "100%", padding: "11px 13px", border: "1px solid #ccc", borderRadius: "7px", fontSize: "14px", boxSizing: "border-box", outline: "none" };
const button     = { width: "100%", padding: "13px", background: "#003366", color: "#fff", border: "none", borderRadius: "7px", cursor: "pointer", fontSize: "15px", marginTop: "6px" };

export default LoginPage;
