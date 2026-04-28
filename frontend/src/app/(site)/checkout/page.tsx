"use client";

import { ChangeEvent, FormEvent, useEffect, useMemo, useState } from "react";
import Image from "next/image";
import Link from "next/link";
import { useRouter } from "next/navigation";
import { CardElement, Elements, useElements, useStripe } from "@stripe/react-stripe-js";
import { loadStripe } from "@stripe/stripe-js";
import toast from "react-hot-toast";

import { useAuth } from "@/app/context/AuthContext";
import { useCart } from "@/hooks/useCart";
import { orderService } from "@/services/orderService";
import { formatPrice } from "@/utils/formatPrice";

const stripePublishableKey = process.env.NEXT_PUBLIC_STRIPE_PUBLISHABLE_KEY || "";
const stripePromise = stripePublishableKey ? loadStripe(stripePublishableKey) : null;

type CheckoutFormData = {
  firstName: string;
  lastName: string;
  email: string;
  phone: string;
  address: string;
  city: string;
  state: string;
  postalCode: string;
  country: string;
};

const cardElementOptions = {
  hidePostalCode: true,
  style: {
    base: {
      color: "#1f2937",
      fontFamily: "DM Sans, system-ui, sans-serif",
      fontSize: "16px",
      "::placeholder": {
        color: "#9ca3af",
      },
    },
    invalid: {
      color: "#dc2626",
    },
  },
};

function CheckoutContent() {
  const router = useRouter();
  const stripe = useStripe();
  const elements = useElements();
  const { user, loading: authLoading } = useAuth();
  const { cartDetails, totalPrice, clearCart } = useCart();
  const cartItems = Object.values(cartDetails || {});

  const [isSubmitting, setIsSubmitting] = useState(false);
  const [errorMessage, setErrorMessage] = useState("");
  const [formData, setFormData] = useState<CheckoutFormData>({
    firstName: user?.first_name || "",
    lastName: user?.last_name || "",
    email: user?.email || "",
    phone: user?.phone_number || "",
    address: "",
    city: "",
    state: "",
    postalCode: "",
    country: "US",
  });

  const fullName = useMemo(
    () => `${formData.firstName} ${formData.lastName}`.trim(),
    [formData.firstName, formData.lastName]
  );

  const handleInputChange =
    (key: keyof CheckoutFormData) => (event: ChangeEvent<HTMLInputElement>) => {
      setFormData((prev) => ({ ...prev, [key]: event.target.value }));
    };

  useEffect(() => {
    if (!user) return;

    setFormData((prev) => ({
      ...prev,
      firstName: prev.firstName || user.first_name || "",
      lastName: prev.lastName || user.last_name || "",
      email: prev.email || user.email || "",
      phone: prev.phone || user.phone_number || "",
    }));
  }, [user]);

  const handleSubmit = async (event: FormEvent<HTMLFormElement>) => {
    event.preventDefault();
    setErrorMessage("");

    if (!user) {
      toast.error("Please sign in to complete checkout.");
      router.push("/signin");
      return;
    }

    if (!stripe || !elements) {
      setErrorMessage("Stripe is not ready yet. Please try again.");
      return;
    }

    if (cartItems.length === 0) {
      setErrorMessage("Your cart is empty.");
      return;
    }

    const cardElement = elements.getElement(CardElement);
    if (!cardElement) {
      setErrorMessage("Card form is not available.");
      return;
    }

    setIsSubmitting(true);

    let paymentIntentId: string | null = null;
    let orderId: string | null = null;
    
    try {
      const itemsPayload = cartItems.map((item: any) => {
        const productId = item.product_id || item.productId || "";
        return {
          product_id: productId,
          quantity: item.quantity || 1,
          price: item.price,
        };
      });

      const createdOrder = await orderService.createOrder({
        items: itemsPayload,
        shipping_address: {
          street: formData.address,
          city: formData.city,
          state: formData.state,
          zip: formData.postalCode,
          country: formData.country,
        },
        payment_method: "card",
      });
      orderId = createdOrder.id;

      const intent = await orderService.createPaymentIntent(createdOrder.id);
      paymentIntentId = intent.payment_intent_id;
      const countryCode = formData.country.trim().toUpperCase();

      const confirmation = await stripe.confirmCardPayment(intent.client_secret, {
        payment_method: {
          card: cardElement,
          billing_details: {
            name: fullName || user.email,
            email: formData.email,
            phone: formData.phone,
            address: {
              line1: formData.address,
              city: formData.city,
              state: formData.state,
              postal_code: formData.postalCode,
              country: countryCode.length === 2 ? countryCode : undefined,
            },
          },
        },
      });

      if (confirmation.error) {
        throw new Error(confirmation.error.message || "Card confirmation failed");
      }

      if (!confirmation.paymentIntent) {
        throw new Error("Stripe did not return a payment intent.");
      }

      await orderService.confirmPayment(confirmation.paymentIntent.id, "card");
      clearCart();
      toast.success("Payment successful. Your order has been placed.");
      router.push("/dashboard/orders");
    } catch (error: any) {
      // If order was created but payment failed, cancel the order
      if (orderId) {
        try {
          await orderService.cancelOrder(orderId);
        } catch (cancelError) {
          console.error("Failed to cancel order:", cancelError);
        }
      }
      const message = error?.response?.data?.error || error?.message || "Checkout failed";
      setErrorMessage(message);
      toast.error(message);
    } finally {
      setIsSubmitting(false);
    }
  };

  if (authLoading) {
    return (
      <section className="pb-20">
        <div className="container py-20 text-center text-dark-4">Loading checkout...</div>
      </section>
    );
  }

  if (!user) {
    return (
      <section className="pb-20">
        <div className="container">
          <div className="text-center py-20">
            <h2 className="font-bold text-3xl text-dark mb-4">Sign in required</h2>
            <p className="text-dark-4 mb-8">Please sign in to complete checkout.</p>
            <Link
              href="/signin"
              className="inline-block px-8 py-3 bg-blue text-white font-medium rounded-lg hover:bg-blue-dark transition-colors"
            >
              Go to Sign In
            </Link>
          </div>
        </div>
      </section>
    );
  }

  if (cartItems.length === 0) {
    return (
      <section className="pb-20">
        <div className="container">
          <div className="text-center py-20">
            <h2 className="font-bold text-3xl text-dark mb-4">Your cart is empty</h2>
            <p className="text-dark-4 mb-8">Add some products to your cart first.</p>
            <Link
              href="/shop-with-sidebar"
              className="inline-block px-8 py-3 bg-blue text-white font-medium rounded-lg hover:bg-blue-dark transition-colors"
            >
              Browse Products
            </Link>
          </div>
        </div>
      </section>
    );
  }

  return (
    <section className="pb-20">
      <div className="container">
        <h2 className="font-bold text-3xl text-dark mb-8">Checkout</h2>

        <form className="grid grid-cols-1 lg:grid-cols-2 gap-8" onSubmit={handleSubmit}>
          <div>
            <div className="bg-white rounded-xl border border-gray-3 p-6 mb-6">
              <h3 className="font-semibold text-xl text-dark mb-4">Billing Details</h3>

              <div className="space-y-4">
                <div className="grid grid-cols-2 gap-4">
                  <div>
                    <label className="block text-sm font-medium text-dark mb-1">First Name</label>
                    <input
                      type="text"
                      value={formData.firstName}
                      onChange={handleInputChange("firstName")}
                      required
                      className="w-full px-4 py-2 border border-gray-3 rounded-lg focus:outline-none focus:border-blue"
                    />
                  </div>
                  <div>
                    <label className="block text-sm font-medium text-dark mb-1">Last Name</label>
                    <input
                      type="text"
                      value={formData.lastName}
                      onChange={handleInputChange("lastName")}
                      required
                      className="w-full px-4 py-2 border border-gray-3 rounded-lg focus:outline-none focus:border-blue"
                    />
                  </div>
                </div>

                <div>
                  <label className="block text-sm font-medium text-dark mb-1">Email</label>
                  <input
                    type="email"
                    value={formData.email}
                    onChange={handleInputChange("email")}
                    required
                    className="w-full px-4 py-2 border border-gray-3 rounded-lg focus:outline-none focus:border-blue"
                  />
                </div>

                <div>
                  <label className="block text-sm font-medium text-dark mb-1">Phone</label>
                  <input
                    type="tel"
                    value={formData.phone}
                    onChange={handleInputChange("phone")}
                    required
                    className="w-full px-4 py-2 border border-gray-3 rounded-lg focus:outline-none focus:border-blue"
                  />
                </div>

                <div>
                  <label className="block text-sm font-medium text-dark mb-1">Address</label>
                  <input
                    type="text"
                    value={formData.address}
                    onChange={handleInputChange("address")}
                    required
                    className="w-full px-4 py-2 border border-gray-3 rounded-lg focus:outline-none focus:border-blue"
                  />
                </div>

                <div className="grid grid-cols-2 gap-4">
                  <div>
                    <label className="block text-sm font-medium text-dark mb-1">City</label>
                    <input
                      type="text"
                      value={formData.city}
                      onChange={handleInputChange("city")}
                      required
                      className="w-full px-4 py-2 border border-gray-3 rounded-lg focus:outline-none focus:border-blue"
                    />
                  </div>
                  <div>
                    <label className="block text-sm font-medium text-dark mb-1">State</label>
                    <input
                      type="text"
                      value={formData.state}
                      onChange={handleInputChange("state")}
                      required
                      className="w-full px-4 py-2 border border-gray-3 rounded-lg focus:outline-none focus:border-blue"
                    />
                  </div>
                </div>

                <div className="grid grid-cols-2 gap-4">
                  <div>
                    <label className="block text-sm font-medium text-dark mb-1">Postal Code</label>
                    <input
                      type="text"
                      value={formData.postalCode}
                      onChange={handleInputChange("postalCode")}
                      required
                      className="w-full px-4 py-2 border border-gray-3 rounded-lg focus:outline-none focus:border-blue"
                    />
                  </div>
                  <div>
                    <label className="block text-sm font-medium text-dark mb-1">Country</label>
                    <input
                      type="text"
                      value={formData.country}
                      onChange={handleInputChange("country")}
                      required
                      className="w-full px-4 py-2 border border-gray-3 rounded-lg focus:outline-none focus:border-blue"
                    />
                  </div>
                </div>
              </div>
            </div>

            <div className="bg-white rounded-xl border border-gray-3 p-6">
              <h3 className="font-semibold text-xl text-dark mb-4">Card Details</h3>
              <div className="p-4 border border-gray-3 rounded-lg">
                <CardElement options={cardElementOptions} />
              </div>
              <p className="text-xs text-dark-4 mt-2">
                Use Stripe test card `4242 4242 4242 4242` with any future date and CVC.
              </p>
            </div>
          </div>

          <div>
            <div className="bg-white rounded-xl border border-gray-3 p-6 sticky top-24">
              <h3 className="font-semibold text-xl text-dark mb-4">Order Summary</h3>

              <div className="space-y-4 mb-6">
                {cartItems.map((item) => (
                  <div key={item.id} className="flex items-center gap-4">
                    <div className="w-16 h-16 relative bg-[#F6F7FB] rounded-lg overflow-hidden flex-shrink-0">
                      <Image
                        src={item.image || "/images/products/placeholder.jpg"}
                        alt={item.name}
                        fill
                        className="object-cover"
                      />
                    </div>
                    <div className="flex-1">
                      <h4 className="font-medium text-dark text-sm">{item.name}</h4>
                      <p className="text-dark-4 text-sm">Qty: {item.quantity || 1}</p>
                    </div>
                    <div className="font-medium text-dark">
                      {formatPrice(item.price * (item.quantity || 1))}
                    </div>
                  </div>
                ))}
              </div>

              <div className="border-t border-gray-3 pt-4 space-y-3">
                <div className="flex justify-between text-dark-4">
                  <span>Subtotal</span>
                  <span>{formatPrice(totalPrice)}</span>
                </div>
                <div className="flex justify-between text-dark-4">
                  <span>Shipping</span>
                  <span>Included</span>
                </div>
                <div className="flex justify-between font-semibold text-dark text-lg">
                  <span>Total</span>
                  <span>{formatPrice(totalPrice)}</span>
                </div>
              </div>

              {errorMessage ? (
                <p className="mt-4 text-sm text-red-600">{errorMessage}</p>
              ) : null}

              <button
                type="submit"
                disabled={isSubmitting || !stripe || !elements}
                className="w-full py-3 mt-6 bg-blue text-white font-medium rounded-lg hover:bg-blue-dark transition-colors disabled:opacity-60 disabled:cursor-not-allowed"
              >
                {isSubmitting ? "Processing Payment..." : "Pay & Place Order"}
              </button>
            </div>
          </div>
        </form>
      </div>
    </section>
  );
}

export default function CheckoutPage() {
  if (!stripePromise) {
    return (
      <section className="pb-20">
        <div className="container">
          <div className="text-center py-20">
            <h2 className="font-bold text-3xl text-dark mb-4">Stripe is not configured</h2>
            <p className="text-dark-4">
              Set <code>NEXT_PUBLIC_STRIPE_PUBLISHABLE_KEY</code> in <code>frontend/.env</code>.
            </p>
          </div>
        </div>
      </section>
    );
  }

  return (
    <Elements stripe={stripePromise}>
      <CheckoutContent />
    </Elements>
  );
}
