import { useState } from "react";
import emailjs from "@emailjs/browser";

export default function Register() {
  const [username, setUsername] = useState("");
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [confirmPassword, setConfirmPassword] = useState("");

  const [otp, setOtp] = useState("");
  const [generatedOtp, setGeneratedOtp] = useState("");
  const [step, setStep] = useState(1);

  const [error, setError] = useState("");
  const [success, setSuccess] = useState("");
  const [loading, setLoading] = useState(false);

  // EMAILJS CONFIG – keep these in .env in real projects
  const SERVICE_ID = "service_xel2c1u";
  const TEMPLATE_ID = "template_po70fpx";
  const PUBLIC_KEY = "7QKHeOV5_KrMcEue5";

  // STEP 1 — Send OTP
  const sendOtp = async (e) => {
    e.preventDefault();
    setError("");
    setSuccess("");

    if (!username || !email || !password) {
      setError("All fields are required before sending OTP.");
      return;
    }
    if (password !== confirmPassword) {
      setError("Passwords do not match.");
      return;
    }

    const newOtp = Math.floor(100000 + Math.random() * 900000).toString();
    setGeneratedOtp(newOtp);
    setLoading(true);

    try {
      // Make sure your EmailJS template uses the same variable names
      // e.g. {{otp}} and {{email}} (or {{to_email}})
      await emailjs.send(
        SERVICE_ID,
        TEMPLATE_ID,
        {
          email: email,   // or to_email: email  ← match your template!
          otp: newOtp,
          // username: username,  // add if your template needs it
        },
        PUBLIC_KEY
      );

      setStep(2);
      setSuccess("OTP sent to your email!");
    } catch (err) {
      console.error("EmailJS error:", err);
      // err is usually { status: number, text: string }
      const msg =
        err?.text ||
        err?.message ||
        (typeof err === "string" ? err : "Failed to send OTP. Check console.");
      setError(msg);
      setGeneratedOtp(""); // clear so user can't guess
    } finally {
      setLoading(false);
    }
  };

  // STEP 2 — Verify OTP
  const verifyOtp = (e) => {
    e.preventDefault();
    setError("");
    setSuccess("");

    if (!otp) {
      setError("Please enter the OTP.");
      return;
    }
    if (otp !== generatedOtp) {
      setError("Invalid OTP! Please try again.");
      return;
    }

    const userData = { username, email, password };
    localStorage.setItem("user", JSON.stringify(userData));

    setSuccess("Registration successful!");
    setTimeout(() => {
      window.location.href = "/login";
    }, 1500);
  };

  return (
    <div className="flex justify-center items-center h-screen bg-gray-100">
      <form className="bg-white p-8 rounded-2xl shadow-xl w-96" onSubmit={(e) => e.preventDefault()}>
        <h2 className="text-3xl font-bold text-center mb-6 text-gray-800">
          Create Account
        </h2>

        {error && <p className="text-red-500 text-center mb-3">{error}</p>}
        {success && (
          <p className="text-green-600 text-center mb-3">{success}</p>
        )}

        {step === 1 && (
          <>
            <input
              type="text"
              placeholder="Username"
              className="w-full p-3 mb-3 border rounded-lg"
              value={username}
              onChange={(e) => setUsername(e.target.value)}
            />

            <input
              type="email"
              placeholder="Email Address"
              className="w-full p-3 mb-3 border rounded-lg"
              value={email}
              onChange={(e) => setEmail(e.target.value)}
            />

            <input
              type="password"
              placeholder="Password"
              className="w-full p-3 mb-3 border rounded-lg"
              value={password}
              onChange={(e) => setPassword(e.target.value)}
            />

            <input
              type="password"
              placeholder="Confirm Password"
              className="w-full p-3 mb-5 border rounded-lg"
              value={confirmPassword}
              onChange={(e) => setConfirmPassword(e.target.value)}
            />

            <button
              type="button"
              onClick={sendOtp}
              disabled={loading}
              className="bg-black text-white w-full py-3 rounded-lg hover:bg-gray-800 disabled:opacity-50"
            >
              {loading ? "Sending..." : "Send OTP"}
            </button>
          </>
        )}

        {step === 2 && (
          <>
            <input
              type="text"          // use text, not number (leading zeros)
              inputMode="numeric"
              placeholder="Enter OTP"
              className="w-full p-3 mb-3 border rounded-lg"
              value={otp}
              onChange={(e) => setOtp(e.target.value)}
              required
            />

            <button
              type="button"
              onClick={verifyOtp}
              className="bg-green-600 text-white w-full py-3 rounded-lg"
            >
              Verify OTP & Register
            </button>

            <button
              type="button"
              onClick={() => {
                setStep(1);
                setOtp("");
                setError("");
                setSuccess("");
              }}
              className="w-full mt-3 bg-gray-300 text-black py-2 rounded"
            >
              Back
            </button>
          </>
        )}
      </form>
    </div>
  );
}