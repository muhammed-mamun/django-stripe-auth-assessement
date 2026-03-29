
function App() {
  const product = {
    "id": "chatbot_pro_001",
    "name": "Chatbot Pro Subscription",
    "description": "Unlock premium AI chatbot features with unlimited access.",
    "price": 20,
    "currency": "USD",
    "amount_in_cents": 2000,
    "features": [
      "Unlimited chatbot usage",
      "Faster response time",
      "Priority support",
      "Access to premium AI models"
    ],
    "is_subscription": false,
    "billing_type": "one-time",
    "image": "https://www.freepik.com/free-photos-vectors/chatbot",
    "cta": {
      "text": "Upgrade Now",
      "action": "/api/payment/create-checkout-session/"
    }
  }
  return (
    <div>
      <p className="text-4xl font-bold text-center">Hello</p>
    </div>

  )
}

export default App
