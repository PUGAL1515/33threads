import { useState, useEffect } from "react";
import { useNavigate } from "react-router-dom";

export default function EditProfile() {
  const navigate = useNavigate();
  const [form, setForm] = useState({
    username: "",
    email: "",
    first_name: "",
    last_name: "",
  });

  useEffect(() => {
    const token = localStorage.getItem("accessToken");

    fetch("http://127.0.0.1:8000/api/auth/profile/", {
      headers: { Authorization: `Bearer ${token}` },
    })
      .then((res) => res.json())
      .then((data) => setForm(data));
  }, []);

  const handleSubmit = async (e) => {
    e.preventDefault();

    const token = localStorage.getItem("accessToken");

    const res = await fetch("http://127.0.0.1:8000/api/auth/profile/", {
      method: "PUT",
      headers: {
        "Content-Type": "application/json",
        Authorization: `Bearer ${token}`,
      },
      body: JSON.stringify(form),
    });

    const data = await res.json();
    if (res.ok) {
      localStorage.setItem("user", JSON.stringify(data.user));
      navigate("/profile");
    }
  };

  return (
    <div className="p-10 max-w-xl mx-auto">
      <h1 className="text-3xl font-bold mb-5">Edit Profile</h1>

      <form onSubmit={handleSubmit} className="space-y-4">
        {["username", "email", "first_name", "last_name"].map((field) => (
          <input
            key={field}
            className="w-full p-2 border rounded-lg"
            placeholder={field.replace("_", " ")}
            value={form[field]}
            onChange={(e) => setForm({ ...form, [field]: e.target.value })}
          />
        ))}

        <button className="bg-black text-white px-4 py-2 rounded-lg">
          Save Changes
        </button>
      </form>
    </div>
  );
}
