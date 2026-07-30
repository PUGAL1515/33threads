// src/pages/ThankYou.jsx → FINAL VERSION

import { useLocation, useNavigate } from "react-router-dom";
import { CheckCircle, Package, Truck, Home, ArrowLeft } from "lucide-react";

export default function ThankYou() {
  const { state } = useLocation();
  const navigate = useNavigate();
  const order = state?.order;
  const paymentMode = state?.paymentMode || "Cash on Delivery";

  if (!order) {
    return (
      <div className="min-h-screen flex items-center justify-center">
        <div className="text-center">
          <p className="text-2xl text-red-600 mb-6">No order found!</p>
          <button onClick={() => navigate("/")} className="bg-black text-white px-8 py-3 rounded-xl">
            Go Home
          </button>
        </div>
      </div>
    );
  }

  return (
    <div className="min-h-screen bg-gradient-to-br from-green-50 via-teal-50 to-blue-50 pt-20 px-4">
      <div className="max-w-4xl mx-auto">

        {/* Success Animation */}
        <div className="text-center mb-10">
          <CheckCircle className="w-32 h-32 text-green-600 mx-auto animate-pulse" />
          <h1 className="text-6xl font-bold text-green-700 mt-6">Thank You!</h1>
          <p className="text-2xl text-gray-700 mt-4">Your order has been placed successfully</p>
        </div>

        {/* Order Card */}
        <div className="bg-white rounded-3xl shadow-2xl p-10 mb-10">
          <div className="text-center mb-8">
            <p className="text-3xl font-bold text-purple-700">Order #{order.order_number}</p>
            <p className="text-xl text-gray-600 mt-2">
              Total Amount: <strong className="text-green-600">₹{order.grand_total}</strong>
            </p>
            <p className="text-lg text-gray-600 mt-2">Payment: <strong>{paymentMode}</strong></p>
          </div>

          {/* Status Timeline */}
          <div className="grid grid-cols-1 md:grid-cols-3 gap-8 text-center">
            <div className="flex flex-col items-center">
              <div className="w-20 h-20 bg-orange-100 rounded-full flex items-center justify-center mb-3">
                <Package className="w-10 h-10 text-orange-600" />
              </div>
              <p className="font-bold text-gray-800">Order Confirmed</p>
            </div>
            <div className="flex flex-col items-center">
              <div className="w-20 h-20 bg-blue-100 rounded-full flex items-center justify-center mb-3">
                <Truck className="w-10 h-10 text-blue-600" />
              </div>
              <p className="font-bold text-gray-800">Shipped in 24 hrs</p>
            </div>
            <div className="flex flex-col items-center">
              <div className="w-20 h-20 bg-green-100 rounded-full flex items-center justify-center mb-3">
                <Home className="w-10 h-10 text-green-600" />
              </div>
              <p className="font-bold text-gray-800">Delivered in 5-7 days</p>
            </div>
          </div>

          <div className="mt-10 text-center text-gray-600">
            <p>You will receive an SMS when your order is out for delivery</p>
            <p className="mt-2 text-sm">Need help? Contact us at <strong>support@yourstore.com</strong></p>
          </div>
        </div>

        {/* Action Buttons */}
        <div className="flex justify-center gap-6">
          <button
            onClick={() => navigate("/")}
            className="px-10 py-4 bg-gradient-to-r from-purple-600 to-pink-600 text-white rounded-xl font-bold text-xl hover:scale-105 transition"
          >
            Continue Shopping
          </button>
          <button
            onClick={() => navigate("/orders")}
            className="px-10 py-4 bg-black text-white rounded-xl font-bold text-xl hover:bg-gray-800 transition"
          >
            View Orders
          </button>
        </div>

        <button
          onClick={() => navigate(-1)}
          className="fixed bottom-8 left-8 bg-gray-200 p-4 rounded-full shadow-lg hover:bg-gray-300 transition"
        >
          <ArrowLeft className="w-6 h-6" />
        </button>
      </div>
    </div>
  );
}