import { useEffect, useMemo, useState } from "react";
import {
  ResponsiveContainer,
  LineChart,
  Line,
  BarChart,
  Bar,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
} from "recharts";

import { Wallet, Package, Users, ShoppingCart } from "lucide-react";

import "./App.css";
import Products from "./components/Products";
import Customers from "./components/Customers";
import Sales from "./components/Sales";
import Inventory from "./components/Inventory";

function App() {
  const [activePage, setActivePage] = useState("dashboard");

  const [products, setProducts] = useState([]);
  const [customers, setCustomers] = useState([]);
  const [sales, setSales] = useState([]);
  const [saleSummary, setSaleSummary] = useState(null);

  const [salesForecast, setSalesForecast] = useState(null);
  const [forecastLoading, setForecastLoading] = useState(true);
  const [forecastError, setForecastError] = useState("");

  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  const [chatMessages, setChatMessages] = useState([
    {
      role: "assistant",
      content: "Hello! I'm your AI ERP Assistant. How can I help you today?",
    },
  ]);

  const [chatInput, setChatInput] = useState("");
  const [chatLoading, setChatLoading] = useState(false);

  useEffect(() => {
    let cancelled = false;

    const loadDashboardData = async () => {
      try {
        const [
          productsResponse,
          customersResponse,
          salesResponse,
          summaryResponse,
        ] = await Promise.all([
          fetch("http://127.0.0.1:8000/products"),
          fetch("http://127.0.0.1:8000/customers"),
          fetch("http://127.0.0.1:8000/sales"),
          fetch("http://127.0.0.1:8000/reports/sales-summary"),
        ]);

        if (
          !productsResponse.ok ||
          !customersResponse.ok ||
          !salesResponse.ok ||
          !summaryResponse.ok
        ) {
          throw new Error("Could not load all dashboard data.");
        }

        const [productsData, customersData, salesData, summaryData] =
          await Promise.all([
            productsResponse.json(),
            customersResponse.json(),
            salesResponse.json(),
            summaryResponse.json(),
          ]);

        if (cancelled) return;

        setProducts(productsData.products || []);
        setCustomers(customersData.customers || []);
        setSales(salesData.sales || []);
        setSaleSummary(summaryData);
        setError("");
      } catch (err) {
        if (!cancelled) {
          setError(err.message || "Could not load dashboard data.");
        }
      } finally {
        if (!cancelled) {
          setLoading(false);
        }
      }
    };

    loadDashboardData();

    const intervalId = setInterval(loadDashboardData, 30000);

    return () => {
      cancelled = true;
      clearInterval(intervalId);
    };
  }, []);

  useEffect(() => {
    let cancelled = false;

    const loadSalesForecast = async () => {
      try {
        const response = await fetch(
          "http://127.0.0.1:8000/reports/sales-forecast",
        );

        if (!response.ok) {
          throw new Error("Could not load sales forecast.");
        }

        const data = await response.json();

        if (!cancelled) {
          setSalesForecast(data);
          setForecastError("");
        }
      } catch (err) {
        if (!cancelled) {
          setForecastError(err.message || "Could not load sales forecast.");
        }
      } finally {
        if (!cancelled) {
          setForecastLoading(false);
        }
      }
    };

    loadSalesForecast();

    const intervalId = setInterval(loadSalesForecast, 30000);

    return () => {
      cancelled = true;
      clearInterval(intervalId);
    };
  }, []);

  const dailyRevenue = useMemo(() => {
    const revenueByDate = {};

    sales.forEach((sale) => {
      if (!sale.sale_date) return;

      const date = sale.sale_date.slice(0, 10);
      revenueByDate[date] =
        (revenueByDate[date] || 0) + Number(sale.total_amount || 0);
    });

    return Object.entries(revenueByDate)
      .map(([date, revenue]) => ({
        date,
        label: new Date(`${date}T00:00:00`).toLocaleDateString("en-IN", {
          day: "numeric",
          month: "short",
        }),
        revenue,
      }))
      .sort((a, b) => a.date.localeCompare(b.date));
  }, [sales]);

  const recentSales = useMemo(() => {
    return [...sales]
      .sort((a, b) => {
        const dateA = new Date(a.sale_date.replace(" ", "T"));
        const dateB = new Date(b.sale_date.replace(" ", "T"));
        return dateB - dateA;
      })
      .slice(0, 5);
  }, [sales]);

  const money = (amount) =>
    `Rs. ${Number(amount || 0).toLocaleString("en-IN")}`;

  const sendMessage = async () => {
    const message = chatInput.trim();

    if (!message || chatLoading) return;

    setChatMessages((previous) => [
      ...previous,
      { role: "user", content: message },
    ]);

    setChatInput("");
    setChatLoading(true);

    try {
      const response = await fetch("http://127.0.0.1:8000/ai/chat", {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
        },
        body: JSON.stringify({ message }),
      });

      const data = await response.json();

      if (!response.ok || data.error) {
        throw new Error(data.error || "Failed to get an AI response.");
      }

      setChatMessages((previous) => [
        ...previous,
        { role: "assistant", content: data.reply },
      ]);
    } catch (err) {
      setChatMessages((previous) => [
        ...previous,
        {
          role: "assistant",
          content: `Sorry, something went wrong: ${err.message}`,
        },
      ]);
    } finally {
      setChatLoading(false);
    }
  };

  return (
    <div className="app">
      <aside className="sidebar">
        <h2>AI ERP</h2>

        <nav>
          <a
            href="#dashboard"
            className={activePage === "dashboard" ? "active" : ""}
            onClick={(e) => {
              e.preventDefault();
              setActivePage("dashboard");
            }}
          >
            Dashboard
          </a>

          <a
            href="#products"
            className={activePage === "products" ? "active" : ""}
            onClick={(e) => {
              e.preventDefault();
              setActivePage("products");
            }}
          >
            Products
          </a>

          <a
            href="#customers"
            className={activePage === "customers" ? "active" : ""}
            onClick={(e) => {
              e.preventDefault();
              setActivePage("customers");
            }}
          >
            Customers
          </a>

          <a
            href="#sales"
            className={activePage === "sales" ? "active" : ""}
            onClick={(e) => {
              e.preventDefault();
              setActivePage("sales");
            }}
          >
            Sales
          </a>

          <a
            href="#inventory"
            className={activePage === "inventory" ? "active" : ""}
            onClick={(e) => {
              e.preventDefault();
              setActivePage("inventory");
            }}
          >
            Inventory
          </a>

          <a
            href="#ai-assistant"
            onClick={(e) => {
              e.preventDefault();
              setActivePage("dashboard");
              setTimeout(() => {
                document.getElementById("ai-assistant")?.scrollIntoView({
                  behavior: "smooth",
                  block: "start",
                });
              }, 0);
            }}
          >
            AI Assistant
          </a>
        </nav>
      </aside>

      <main className="main-content">
        <header className="topbar">
          <div>
            <h1>AI ERP Assistant</h1>
            <p>Welcome to your business dashboard.</p>
          </div>

          <div className="profile">Admin</div>
        </header>

        {activePage === "dashboard" && (
          <section className="dashboard" id="dashboard">
            <h2>Dashboard Overview</h2>
            {error && (
              <p className="customers-message customers-error">
                Dashboard update failed: {error}
              </p>
            )}

            <div className="cards">
              <div className="card">
                <div className="revenue-header">
                  <div className="card-icon revenue-icon">
                    <Wallet size={22} />
                  </div>

                  <div className="revenue-info">
                    <p>Total Revenue</p>
                    <h3>
                      {saleSummary
                        ? money(saleSummary.total_revenue)
                        : loading
                          ? "Loading..."
                          : "Unavailable"}
                    </h3>
                    <span>
                      {saleSummary
                        ? `${saleSummary.total_sales} sales transactions`
                        : "Sales revenue"}
                    </span>
                  </div>
                </div>
              </div>

              <div className="card">
                <div className="revenue-header">
                  <div className="card-icon products-icon">
                    <Package size={22} />
                  </div>
                  <div className="revenue-info">
                    <p>Total Products</p>
                    <h3>{loading ? "Loading..." : products.length}</h3>
                    <span>Products in inventory</span>
                  </div>
                </div>
              </div>

              <div className="card">
                <div className="revenue-header">
                  <div className="card-icon customers-icon">
                    <Users size={22} />
                  </div>
                  <div className="revenue-info">
                    <p>Total Customers</p>
                    <h3>{loading ? "Loading..." : customers.length}</h3>
                    <span>Registered customers</span>
                  </div>
                </div>
              </div>

              <div className="card">
                <div className="revenue-header">
                  <div className="card-icon average-icon">
                    <ShoppingCart size={22} />
                  </div>
                  <div className="revenue-info">
                    <p>Average Sale</p>
                    <h3>
                      {saleSummary
                        ? money(saleSummary.average_sale_amount)
                        : loading
                          ? "Loading..."
                          : "Unavailable"}
                    </h3>
                    <span>Average transaction value</span>
                  </div>
                </div>
              </div>
            </div>

            <div className="dashboard-charts">
              <div className="chart-card">
                <div className="chart-card-header">
                  <div>
                    <h3>Revenue Overview</h3>
                    <p>Daily revenue from recorded sales</p>
                  </div>
                </div>

                {dailyRevenue.length > 0 ? (
                  <div className="chart-container">
                    <ResponsiveContainer width="100%" height="100%">
                      <LineChart
                        data={dailyRevenue}
                        margin={{ top: 8, right: 16, left: 8, bottom: 4 }}
                      >
                        <CartesianGrid strokeDasharray="3 3" vertical={false} />
                        <XAxis dataKey="label" tick={{ fontSize: 12 }} />
                        <YAxis
                          width={85}
                          tick={{ fontSize: 12 }}
                          tickFormatter={(value) =>
                            value >= 1000
                              ? `Rs. ${(value / 1000).toFixed(0)}k`
                              : `Rs. ${value}`
                          }
                        />
                        <Tooltip
                          formatter={(value) => [money(value), "Revenue"]}
                          labelFormatter={(label) => `Date: ${label}`}
                        />
                        <Line
                          type="monotone"
                          dataKey="revenue"
                          name="Revenue"
                          stroke="#2563eb"
                          strokeWidth={3}
                          dot={{ r: 4 }}
                          activeDot={{ r: 6 }}
                        />
                      </LineChart>
                    </ResponsiveContainer>
                  </div>
                ) : (
                  <div className="chart-empty-state">
                    {loading
                      ? "Loading revenue data..."
                      : "No sales data available yet."}
                  </div>
                )}
              </div>

              <div className="chart-card">
                <div className="chart-card-header">
                  <div>
                    <h3>Sales by Date</h3>
                    <p>Compare revenue across sales dates</p>
                  </div>
                </div>

                {dailyRevenue.length > 0 ? (
                  <div className="chart-container">
                    <ResponsiveContainer width="100%" height="100%">
                      <BarChart
                        data={dailyRevenue}
                        margin={{ top: 8, right: 8, left: 8, bottom: 4 }}
                      >
                        <CartesianGrid strokeDasharray="3 3" vertical={false} />
                        <XAxis dataKey="label" tick={{ fontSize: 12 }} />
                        <YAxis
                          width={75}
                          tick={{ fontSize: 12 }}
                          tickFormatter={(value) =>
                            value >= 1000
                              ? `${(value / 1000).toFixed(0)}k`
                              : value
                          }
                        />
                        <Tooltip
                          formatter={(value) => [money(value), "Revenue"]}
                          labelFormatter={(label) => `Date: ${label}`}
                        />
                        <Bar
                          dataKey="revenue"
                          name="Revenue"
                          fill="#0ea5e9"
                          radius={[6, 6, 0, 0]}
                        />
                      </BarChart>
                    </ResponsiveContainer>
                  </div>
                ) : (
                  <div className="chart-empty-state">
                    {loading
                      ? "Loading sales data..."
                      : "No sales data available yet."}
                  </div>
                )}
              </div>
            </div>

            <div className="chart-card forecast-card">
              <div className="chart-card-header">
                <div>
                  <h3>AI Sales Forecast</h3>
                  <p>Predicted daily revenue for the next 7 days</p>
                </div>
              </div>

              {forecastLoading ? (
                <div className="chart-empty-state">
                  Loading sales forecast...
                </div>
              ) : forecastError ? (
                <div className="chart-empty-state">{forecastError}</div>
              ) : salesForecast?.forecast?.length > 0 ? (
                <>
                  <div className="chart-container">
                    <ResponsiveContainer width="100%" height="100%">
                      <LineChart
                        data={salesForecast.forecast.map((item) => ({
                          ...item,
                          label: new Date(
                            `${item.date}T00:00:00`,
                          ).toLocaleDateString("en-IN", {
                            day: "numeric",
                            month: "short",
                          }),
                        }))}
                        margin={{ top: 8, right: 16, left: 8, bottom: 4 }}
                      >
                        <CartesianGrid strokeDasharray="3 3" vertical={false} />
                        <XAxis dataKey="label" tick={{ fontSize: 12 }} />
                        <YAxis
                          width={85}
                          tick={{ fontSize: 12 }}
                          tickFormatter={(value) =>
                            value >= 1000
                              ? `Rs. ${(value / 1000).toFixed(0)}k`
                              : `Rs. ${value}`
                          }
                        />
                        <Tooltip
                          formatter={(value) => [
                            money(value),
                            "Predicted Revenue",
                          ]}
                          labelFormatter={(label) => `Date: ${label}`}
                        />
                        <Line
                          type="monotone"
                          dataKey="predicted_revenue"
                          name="Predicted Revenue"
                          stroke="#8b5cf6"
                          strokeWidth={3}
                          dot={{ r: 4 }}
                          activeDot={{ r: 6 }}
                        />
                      </LineChart>
                    </ResponsiveContainer>
                  </div>

                  <p className="forecast-note">
                    Demo predictions based on synthetic sample data.
                  </p>

                  <p className="forecast-note">
                    Model: {salesForecast.model} | MAE:{" "}
                    {money(salesForecast.mean_absolute_error)}
                  </p>
                </>
              ) : (
                <div className="chart-empty-state">
                  No forecast data available.
                </div>
              )}
            </div>

            <div className="recent-sales">
              <div className="recent-sales-header">
                <h3>Recent Sales</h3>
                <p>Your latest recorded transactions</p>
              </div>

              <div className="recent-sales-table-wrapper">
                <table className="recent-sales-table">
                  <thead>
                    <tr>
                      <th>Sale ID</th>
                      <th>Customer</th>
                      <th>Date</th>
                      <th>Amount</th>
                    </tr>
                  </thead>

                  <tbody>
                    {recentSales.length > 0 ? (
                      recentSales.map((sale) => (
                        <tr key={sale.sale_id ?? sale.id}>
                          <td>#{sale.sale_id ?? sale.id}</td>
                          <td>
                            {sale.customer_name ||
                              `Customer #${sale.customer_id ?? "—"}`}
                          </td>
                          <td>
                            {sale.sale_date
                              ? new Date(
                                  sale.sale_date.replace(" ", "T"),
                                ).toLocaleDateString("en-IN")
                              : "—"}
                          </td>
                          <td className="recent-sales-amount">
                            {money(sale.total_amount)}
                          </td>
                        </tr>
                      ))
                    ) : (
                      <tr>
                        <td colSpan="4" className="recent-sales-empty">
                          {loading
                            ? "Loading sales..."
                            : "No sales transactions yet."}
                        </td>
                      </tr>
                    )}
                  </tbody>
                </table>
              </div>
            </div>
            <div className="welcome-panel">
              <h2>Your business, in one place.</h2>
              <p>
                Manage products, customers, sales, and inventory from your AI
                ERP Assistant.
              </p>
            </div>
            <div className="ai-pannel" id="ai-assistant">
              <h2>AI Business Assistant</h2>
              <p>Ask questions about your sales, products, and inventory.</p>

              <div className="chat-messages">
                {chatMessages.map((message, index) => (
                  <div
                    key={index}
                    className={
                      message.role === "user"
                        ? "user-message"
                        : "assistant-message"
                    }
                  >
                    {message.content}
                  </div>
                ))}

                {chatLoading && (
                  <div className="assistant-message">Thinking...</div>
                )}
              </div>

              <div className="chatinput">
                <input
                  type="text"
                  placeholder="Ask about your business..."
                  value={chatInput}
                  onChange={(e) => setChatInput(e.target.value)}
                  onKeyDown={(e) => {
                    if (e.key === "Enter") {
                      sendMessage();
                    }
                  }}
                  disabled={chatLoading}
                />

                <button
                  onClick={sendMessage}
                  disabled={chatLoading || !chatInput.trim()}
                >
                  {chatLoading ? "Sending..." : "Send"}
                </button>
              </div>
            </div>
          </section>
        )}

        {activePage === "products" && (
          <section id="products" className="products-section">
            <Products />
          </section>
        )}

        {activePage === "customers" && (
          <section id="customers" className="products-section">
            <Customers />
          </section>
        )}

        {activePage === "sales" && (
          <section id="sales" className="products-section">
            <Sales />
          </section>
        )}

        {activePage === "inventory" && (
          <section id="inventory" className="products-section">
            <Inventory />
          </section>
        )}
      </main>
    </div>
  );
}

export default App;
