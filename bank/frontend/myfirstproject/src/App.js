import React, { useState, useEffect } from 'react';
import { BrowserRouter as Router, Routes, Route, Link,useNavigate,useParams  } from 'react-router-dom';
import './App.css'; // For styles
import bankimage from './bankimage.jpg'; // Replace this with your actual image file
//import loading from './loading.gif'; // Adjust the path as needed
import bot from './bot.png'; // ✅ This matches your filename
import axios from "axios";



function HomePage() {
  const [policy, setPolicy] = useState('');
  const [isLoading, setIsLoading] = useState(true);

  useEffect(() => {
    let isMounted = true;

    const fetchPolicy = async () => {
      setIsLoading(true);
      try {
        const res = await fetch('http://localhost:5000/servi/policy');
        if (!res.ok) throw new Error(`Error: ${res.status}`);
        const data = await res.json();
        console.log('Policy response:', data);
        if (isMounted) setPolicy(data.policy || 'No policy available');
      } catch (error) {
        console.error('Failed to fetch policy:', error);
        if (isMounted) setPolicy('Failed to load policy');
      } finally {
        if (isMounted) setIsLoading(false);
      }
    };

    fetchPolicy();

    return () => { isMounted = false; };
  }, []);

  return (
    <div className="homepage" style={{ backgroundImage: `url(${bankimage})` }}>
      <div className="overlay">
        <h1 className="homepage-title">Welcome to XYZ Bank</h1>

        {isLoading ? (
          <div className="loading-container">
            <img src="/loading.gif" alt="Loading..." className="loading-gif" />
          </div>
        ) : (
          <div className="policy-container">
            <div className="policy-text">{policy}</div>
          </div>
        )}

        <Link to="/register">
          <button className="btn blinking-btn">Register</button>
        </Link>
      </div>
    </div>
  );
}



function RegisterPage() {
  const [policy, setPolicy] = useState('');

  useEffect(() => {
    fetch("http://localhost:5000/servi/policy")
      .then(res => res.json())
     // .then(data => setPolicy(data.policy))
      .catch(err => console.error('Error fetching policy:', err));
  }, []);

  return (
    <div className="register-page">
      <h2>Register Page</h2>
      
      <div className="button-group">
        <Link to="/login"><button className="btn">Login</button></Link>
        <Link to="/signup"><button className="btn">Signup</button></Link>
      </div>
    </div>
  );
}

function LoginPage() {
  const [username, setUsername] = useState('');
  const [password, setPassword] = useState('');
  const [error, setError] = useState('');
  const [message, setMessage] = useState('');
  const navigate = useNavigate();

  // Helper to safely extract error message
  const getErrorMessage = (err) => {
    if (!err) return '';
    if (Array.isArray(err)) return err.map(e => e.msg).join(', ');
    if (typeof err === 'object') {
      if (Array.isArray(err.detail)) return err.detail.map(e => e.msg).join(', ');
      return err.detail || err.message || JSON.stringify(err);
    }
    return String(err);
  };

const regex = /^(?=.*[0-9])(?=.*[!@#$%^&*]).{6,}$/;

const handleSubmit = async (e) => {
  e.preventDefault();
  setError('');
  setMessage('');

  if (!username.trim() || !password) {
    setError('Username and password required');
    return;
  }

  if (!regex.test(password)) {
    setError('Password must be at least 6 characters, include at least one digit and one special character.');
    return;
  }

  try {
    const res = await fetch('http://localhost:5000/auth/login', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ username, password }),
    });

    const data = await res.json();

    if (!res.ok) {
      setError(data.detail || 'Login failed');
      return;
    }

    localStorage.setItem('token', data.access_token);

    // ✅ Set success message
    setMessage(`Login successful! Welcome ${data.username}`);

    // ✅ Optional delay to show message
    setTimeout(() => navigate(`/dashboard/${data.username}`), 1500);

  } catch (err) {
    console.error(err);
    setError('Network error. Please try again.');
  }
};



  return (
    <div className="form-page">
      <div className="form-box">
        <button 
          type="button"
          onClick={() => navigate("/")}
          style={{ backgroundColor: "#6c757d", color: "#fff", border: "none", padding: "5px 10px", borderRadius: "4px", cursor: "pointer", fontSize: "12px", marginBottom: "10px" }}
        >
          ← Home
        </button>

        <h2 className="form-title">Login</h2>
        <form onSubmit={handleSubmit}>
          <input
            type="text"
            placeholder="Username"
            value={username}
            onChange={(e) => setUsername(e.target.value)}
            required
          />
          <input
            type="password"
            placeholder="Password"
            value={password}
            onChange={(e) => setPassword(e.target.value)}
            required
          />
          <button type="submit" className="btn">Login</button>
        </form>

        {error && <p className="error">{error}</p>}
        {message && <p className="success">{message}</p>}
      </div>
    </div>
  );
}



function SignupPage() {
  const [form, setForm] = useState({ username: '', email: '', password: '' });
  const [message, setMessage] = useState('');
  const [error, setError] = useState('');
  const navigate = useNavigate();

  const validatePassword = (password) => {
    // Exactly 6 chars, at least one digit, at least one special char
    const regex = /^(?=.*[0-9])(?=.*[!@#$%^&*])[A-Za-z0-9!@#$%^&*]{6}$/;
    return regex.test(password);
  };

  const getErrorMessage = (err) => {
    if (!err) return '';
    if (Array.isArray(err)) return err.map(e => e.msg).join(', ');
    if (typeof err === 'object') {
      if (Array.isArray(err.detail)) return err.detail.map(e => e.msg).join(', ');
      return err.detail || err.message || JSON.stringify(err);
    }
    return String(err);
  };

  const handleSignup = async () => {
    if (!form.username.trim() || !form.email.trim() || !form.password.trim()) {
      setError("All fields are required");
      return;
    }

    if (!validatePassword(form.password)) {
      setError("Password must be exactly 6 characters, include at least one digit and one special character.");
      return;
    }

    setError('');
    setMessage('');

    try {
      // 1️⃣ Signup API call
      const res = await fetch("http://localhost:5000/auth/signup", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(form),
      });
      const data = await res.json();
      if (!res.ok) {
        setError(getErrorMessage(data));
        return;
      }

      setMessage("Signup successful! Logging in...");

      // 2️⃣ Login immediately
      const loginRes = await fetch("http://localhost:5000/auth/login", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ username: form.username, password: form.password }),
      });
      const loginData = await loginRes.json();
      if (!loginRes.ok) {
        setError(getErrorMessage(loginData));
        return;
      }

      localStorage.setItem("token", loginData.access_token);
      setMessage("Login successful! Redirecting...");

      setTimeout(() => navigate(`/dashboard/${form.username}`), 1000);

    } catch (err) {
      console.error(err);
      setError("Network or server error. Please try again.");
    }
  };

  return (
    <div className="form-page">
      <div className="form-box">
        <h2 className="form-title">Signup</h2>
        <input
          placeholder="Username"
          value={form.username}
          onChange={e => setForm({ ...form, username: e.target.value })}
        />
        <input
          placeholder="Email"
          value={form.email}
          onChange={e => setForm({ ...form, email: e.target.value })}
        />
        <input
          type="password"
          placeholder="Password"
          value={form.password}
          onChange={e => setForm({ ...form, password: e.target.value })}
        />
        {error && <p className="error">{error}</p>}
        {message && <p className="success">{message}</p>}
        <button className="btn" onClick={handleSignup}>Signup</button>
      </div>
    </div>
  );
}



function App() {
  return (
    <Router>
      <Routes>
        <Route path="/" element={<HomePage />} />
        <Route path="/register" element={<RegisterPage />} />
        <Route path="/login" element={<LoginPage />} />
        <Route path="/signup" element={<SignupPage />} />
        <Route path="/dashboard/:username" element={<DashboardPage />} />  {/* ✅ Added */}
      </Routes>
    </Router>
  );
}

function DashboardPage() {
  const { username } = useParams();
  const [userData, setUserData] = useState(null);
  const [amount, setAmount] = useState("");
  const [message, setMessage] = useState("");
  const [error, setError] = useState("");
  const [transactions, setTransactions] = useState([]);
  const [loading, setLoading] = useState(true);
  const [showModal, setShowModal] = useState(false);
  const [showUpdateModal, setShowUpdateModal] = useState(false);
  const [form, setForm] = useState({ username: "", email: "", password: "" });
  const navigate = useNavigate();
  const regex = /^(?=.*[0-9])(?=.*[!@#$%^&*])[A-Za-z0-9!@#$%^&*]{6}$/;

  const token = localStorage.getItem("token");

  // ✅ Centralized function to fetch dashboard
  const fetchDashboard = async () => {
    try {
      const res = await fetch(`http://localhost:5000/user/dashboard/${username}`, { headers: { Authorization: `Bearer ${token}` } });
      const data = await res.json();
      if (!res.ok) return setError(data.detail || "Failed to fetch dashboard");
      setUserData(data);
      setForm({ username: data.username, email: data.email, password: "" });
    } catch {
      setError("Failed to fetch dashboard data");
    }
  };

  // ✅ Centralized function to fetch transaction history
  const fetchHistory = async () => {
    try {
      const res = await fetch(`http://localhost:5000/txn/history/${username}`);
      const data = await res.json();
      setTransactions(data.history || []);
    } catch {
      setTransactions([]);
    }
  };

  useEffect(() => {
    if (!token) {
      setError("Missing token");
      setLoading(false);
      return;
    }

    const init = async () => {
      await fetchDashboard();
      await fetchHistory();
      setLoading(false);
    };
    init();
  }, [username]);

  // ✅ Deposit handler
  const handleDeposit = async () => {
    setError(""); setMessage("");
    const amt = parseFloat(amount);
    if (!amt || amt <= 0) return setError("Enter a valid amount.");

    try {
      const res = await fetch("http://localhost:5000/txn/deposit", {
        method: "POST",
        headers: { "Content-Type": "application/json", Authorization: `Bearer ${token}` },
        body: JSON.stringify({ username, amount: amt }),
      });
      const data = await res.json();
      if (!res.ok) return setError(data.message || "Deposit failed");

      await fetchDashboard();
      await fetchHistory(); // ✅ Refresh history
      setMessage(data.message || "Deposit successful");
      setAmount("");
    } catch {
      setError("Network error during deposit.");
    }
  };

  // ✅ Withdraw handler
  const handleWithdraw = async () => {
    setError(""); setMessage("");
    const amt = parseFloat(amount);
    if (!amt || amt <= 0) return setError("Enter a valid amount.");
    if (amt > userData?.balance) return setError("Insufficient balance.");

    try {
      const res = await fetch("http://localhost:5000/txn/withdraw", {
        method: "POST",
        headers: { "Content-Type": "application/json", Authorization: `Bearer ${token}` },
        body: JSON.stringify({ username, amount: amt }),
      });
      const data = await res.json();
      if (!res.ok) return setError(data.message || "Withdrawal failed");

      await fetchDashboard();
      await fetchHistory(); // ✅ Refresh history
      setMessage(data.message || "Withdrawal successful!");
      setAmount("");
    } catch {
      setError("Network error during withdrawal.");
    }
  };

  const handleLogout = () => {
    localStorage.removeItem("token");
    navigate("/login");
  };

  const handleDelete = async () => {
    if (!window.confirm("Are you sure?")) return;
    try {
      const res = await fetch(`http://localhost:5000/user/dashboard/${username}`, {
        method: "DELETE",
        headers: { Authorization: `Bearer ${token}` }
      });
      const data = await res.json();
      if (res.ok) {
        alert(data.message || "Account deleted successfully");
        localStorage.removeItem("token");
        navigate("/register");
      } else {
        alert(data.message || "Failed to delete");
      }
    } catch {
      alert("Server error. Try again.");
    }
  };

  const handleUpdateSubmit = async () => {
    if (form.password && !regex.test(form.password)) {
      alert("Password must be 6 characters, include 1 number and 1 special char.");
      return;
    }
    try {
      const res = await fetch(`http://localhost:5000/user/UpdateDashboard_Details/${username}`, {
        method: "PUT",
        headers: { "Content-Type": "application/json", Authorization: `Bearer ${token}` },
        body: JSON.stringify({ email: form.email, password: form.password || undefined }),
      });
      const data = await res.json();
      if (!res.ok) return alert(data.detail || data.message || "Update failed");
      setUserData(prev => ({ ...prev, email: form.email }));
      setShowUpdateModal(false);
      setMessage(data.message || "Details updated successfully");
    } catch {
      alert("Update failed. Try again.");
    }
  };

  if (loading) return <div className="loading-screen"><img src="/loading.gif" alt="Loading..." /></div>;
  if (!userData && error) return (
    <div className="dashboard">
      <div className="dashboard-container">
        <h2 style={{ color: "red" }}>Error</h2>
        <p>{error}</p>
        <button onClick={handleLogout} className="btn" style={{ backgroundColor: "#e74c3c", color: "#fff" }}>Go to Login</button>
      </div>
    </div>
  );

  return (
    <div className="dashboard">
      <div className="dashboard-container" style={{ position: "relative" }}>

        {/* Top-right buttons */}
        <div style={{ position: "absolute", top: "15px", right: "15px", display: "flex", flexDirection: "column", gap: "10px" }}>
          <button onClick={handleLogout} className="top-btn logout-btn">Logout</button>
          <button onClick={() => setShowUpdateModal(true)} className="top-btn update-btn">Update</button>
          <button className="top-btn history-btn" onClick={() => setShowModal(true)}>View History</button>
          <button onClick={handleDelete} className="top-btn delete-btn">Delete</button>
        </div>

        {/* User info */}
        <h2 style={{ color: "#0a7fff" }}>Welcome, {userData.username}</h2>
        <p>Account ID: {userData.account_id}</p>
        <p>Email: {userData.email}</p>
        <p>Balance: ₹{userData.balance}</p>
        <p>Registered Date: {userData.Registered_date}</p>

        {/* Deposit & Withdraw Section */}
        <div style={{ marginTop: "20px", display: "flex", flexDirection: "column", gap: "10px" }}>
          <input
            type="number"
            placeholder="Enter amount"
            value={amount}
            onChange={(e) => setAmount(e.target.value)}
            className="input-field"
            style={{ width: "100%" }}
          />
          <button onClick={handleDeposit} className="btn" style={{ width: "100%", backgroundColor: "#27ae60", color: "#fff", padding: "12px" }}>Deposit</button>
          <button onClick={handleWithdraw} className="btn" style={{ width: "100%", backgroundColor: "#2980b9", color: "#fff", padding: "12px" }}>Withdraw</button>
        </div>

        {message && <p style={{ color: "green", marginTop: "10px" }}>{message}</p>}
        {error && <p style={{ color: "red", marginTop: "10px" }}>{error}</p>}

        {/* Transaction Modal */}
        {showModal && (
          <div className="modal-overlay" onClick={() => setShowModal(false)}>
            <div className="modal-content" onClick={e => e.stopPropagation()}>
              <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center" }}>
                <h3>Transaction History</h3>
                <button onClick={() => setShowModal(false)} className="close-btn">❌</button>
              </div>
              <ul className="history-list">
                {transactions.length === 0 ? <li>No transactions yet.</li> : transactions.map((txn, i) => <li key={i}>{txn}</li>)}
              </ul>
            </div>
          </div>
        )}

        {/* Update Modal */}
        {showUpdateModal && (
          <div className="modal-overlay" onClick={() => setShowUpdateModal(false)}>
            <div className="modal-content" onClick={e => e.stopPropagation()} style={{ backgroundColor: "#f0f8f5" }}>
              <h3>Update User Details</h3>
              <div style={{ display: "flex", flexDirection: "column", gap: "8px" }}>
                <input style={inputStyle} type="text" value={form.username} readOnly />
                <input style={inputStyle} type="email" value={form.email} onChange={e => setForm({ ...form, email: e.target.value })} />
                <input style={inputStyle} type="password" placeholder="Enter new password" value={form.password} onChange={e => setForm({ ...form, password: e.target.value })} />
                <div style={{ display: "flex", gap: "10px", marginTop: "10px" }}>
                  <button style={buttonStyle} onClick={handleUpdateSubmit}>Save</button>
                  <button style={closeBtnStyle} onClick={() => setShowUpdateModal(false)}>Cancel</button>
                </div>
              </div>
            </div>
          </div>
        )}

        <FloatingChatbot username={username} token={token} />
      </div>
    </div>
  );
}

// input & button styles
const inputStyle = { padding: "8px", width: "200px", borderRadius: "6px", border: "1px solid #ccc", marginBottom: "10px" };
const buttonStyle = { backgroundColor: "#0af", color: "#fff", border: "none", padding: "10px 20px", borderRadius: "6px", cursor: "pointer" };
const closeBtnStyle = { backgroundColor: "#007bff", color: "#fff", border: "none", padding: "10px 20px", borderRadius: "6px", cursor: "pointer" };


function FloatingChatbot({ username, token }) {
  const [isOpen, setIsOpen] = useState(false);
  const [question, setQuestion] = useState("");
  const [chatHistory, setChatHistory] = useState([]);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");
  const [minimized, setMinimized] = useState(false);

  const handleSend = async () => {
  if (!question.trim()) {
    setError("Please enter a question.");
    return;
  }

  const userQuestion = question.trim();
  setQuestion("");
  setError("");
  setLoading(true);

  try {
    const res = await axios.post(
      "http://127.0.0.1:5043/chatbot",
      { username, questions: userQuestion },
      {
        headers: {
          Authorization: `Bearer ${token}`,
          "Content-Type": "application/json",
        },
      }
    );

    console.log("Chatbot response:", res.data);

    const botReply = res.data.answer || "Sorry, no response from chatbot";

    // 🧹 Replace old history with new question & answer
    setChatHistory([
      { sender: "user", text: userQuestion },
      { sender: "bot", text: botReply },
    ]);

  } catch (err) {
    console.error("❌ Chatbot error:", err);

    setChatHistory([
      { sender: "user", text: userQuestion },
      {
        sender: "bot",
        text: "⚠️ Authentication failed or chatbot service unavailable.",
      },
    ]);
  } finally {
    setLoading(false);
  }
};


  return (
    <div style={{ position: "relative", zIndex: 999 }}>
      {!isOpen && (
        <div style={styles.chatButton} onClick={() => setIsOpen(true)}>
          💬 Chat with Assistant
        </div>
      )}

      {isOpen && (
        <div style={styles.popup}>
          <div style={styles.popupHeader}>
            <div style={styles.headerLeft}>
              <img src={bot} alt="Bot" style={styles.botIcon} />
              <span style={{ fontWeight: "bold", color: "#fff" }}>
                XYZ Bank ChatBot
              </span>
            </div>
            <div style={styles.headerRight}>
              <button
                onClick={() => setMinimized(!minimized)}
                style={styles.headerBtn}
              >
                {minimized ? "🔼" : "🔽"}
              </button>
              <button onClick={() => setIsOpen(false)} style={styles.headerBtn}>
                ✖
              </button>
            </div>
          </div>

          {!minimized && (
            <div style={styles.popupBody}>
              <input
                type="text"
                value={question}
                placeholder="Ask a question related to your bank account"
                onChange={(e) => setQuestion(e.target.value)}
                style={styles.input}
                disabled={loading}
              />
              <button onClick={handleSend} style={styles.sendBtn} disabled={loading}>
                Ask
              </button>

              {loading && (
                <div style={{ textAlign: "center", marginTop: "10px" }}>
                  <img src="/loading.gif" alt="Loading..." style={{ width: "40px" }} />
                </div>
              )}

              {error && <div style={styles.error}>{error}</div>}

              {/* Chat Output */}
              {!loading && chatHistory.length > 0 && (
                <div style={styles.response}>
                  {chatHistory.map((c, idx) => (
                    <div key={idx}>
                      <strong>{c.sender === "user" ? "You" : "Bot"}:</strong>{" "}
                      {c.text}
                    </div>
                  ))}
                </div>
              )}
            </div>
          )}
        </div>
      )}
    </div>
  );
}




// 🎨 Colorful and vibrant styling
const styles = {
    chatButton: {
      position: 'fixed',
      bottom: '10px',
      right: '10px',
      background: 'linear-gradient(45deg, #007bff, #00c6ff)',
      color: '#fff',
      padding: '14px 22px',
      borderRadius: '30px',
      cursor: 'pointer',
      fontWeight: 'bold',
      boxShadow: '0 6px 20px rgba(0,0,0,0.2)',
      zIndex: 1000,
    },
    
  popup: {
    position: 'fixed',
    bottom: '80px',
    right: '20px',
    width: '320px',
    background: 'linear-gradient(180deg, #ffffff, #f0f8ff)',
    borderRadius: '10px',
    boxShadow: '0 10px 30px rgba(0,0,0,0.3)',
    overflow: 'hidden',
    zIndex: 1001,
    fontFamily: 'Arial, sans-serif',
  },
  popupHeader: {
    background: 'linear-gradient(to right, #007bff, #00c6ff)',
    color: '#fff',
    padding: '10px 12px',
    display: 'flex',
    justifyContent: 'space-between',
    alignItems: 'center',
  },
  headerLeft: {
    display: 'flex',
    alignItems: 'center',
  },
  botIcon: {
    width: '26px',
    height: '26px',
    marginRight: '8px',
  },
  headerRight: {
    display: 'flex',
    gap: '8px',
  },
  headerBtn: {
    background: 'transparent',
    border: 'none',
    color: '#fff',
    fontSize: '16px',
    cursor: 'pointer',
  },
  popupBody: {
    padding: '12px',
  },
  input: {
    width: '100%',
    padding: '10px',
    borderRadius: '6px',
    border: '1px solid #ccc',
    marginBottom: '10px',
    boxSizing: 'border-box',
  },
  sendBtn: {
    width: '100%',
    padding: '10px',
    backgroundColor: '#007bff',
    color: '#fff',
    fontWeight: 'bold',
    border: 'none',
    borderRadius: '6px',
    cursor: 'pointer',
  },
  response: {
    marginTop: '10px',
    backgroundColor: '#e8f4ff',
    padding: '10px',
    borderRadius: '6px',
  },
  error: {
    color: 'red',
    marginTop: '8px',
  }
};


export default App;
