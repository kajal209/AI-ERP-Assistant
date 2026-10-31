import { useEffect, useState } from "react";
import "./Customers.css";

function Customers() {
  const [customers, setCustomers] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");
  const [viewMode, setViewMode] = useState("card");

  useEffect(() => {
    const loadCustomers = async () => {
      try {
        const response = await fetch("http://127.0.0.1:8000/customers");

        if (!response.ok) {
          throw new Error("Failed to load customers");
        }

        const data = await response.json();
        setCustomers(data.customers || []);
        setError("");
      } catch (err) {
        setError(err.message || "Something went wrong");
      } finally {
        setLoading(false);
      }
    };

    loadCustomers();
  }, []);

  if (loading) {
    return <p className="customers-message">Loading customers...</p>;
  }

  if (error) {
    return <p className="customers-message customers-error">Error: {error}</p>;
  }

  return (
    <div className="customers-page">
      {/* Page heading */}
      <div className="customers-header">
        <h2>Customers</h2>
        <p className="customers-subtitle">
          View and manage your registered business customers.
        </p>
      </div>

      {/* Customer summary */}
      <div className="customers-summary">
        <div className="customers-summary-icon">👥</div>

        <div>
          <p className="customers-summary-label">Total Customers</p>
          <h3 className="customers-summary-value">{customers.length}</h3>
        </div>
      </div>

      {/* Card and Table view toggle */}
      <div className="customers-view-toggle">
        <button
          type="button"
          className={viewMode === "card" ? "active" : ""}
          onClick={() => setViewMode("card")}
          aria-pressed={viewMode === "card"}
        >
          ▦ Card View
        </button>

        <button
          type="button"
          className={viewMode === "table" ? "active" : ""}
          onClick={() => setViewMode("table")}
          aria-pressed={viewMode === "table"}
        >
          ☰ Table View
        </button>
      </div>

      {/* Empty state */}
      {customers.length === 0 ? (
        <div className="customers-empty-state">
          <h3>No customers yet</h3>
          <p>Your registered customers will appear here.</p>
        </div>
      ) : (
        <>
          {/* Card View */}
          {viewMode === "card" && (
            <div className="customers-grid">
              {customers.map((customer) => (
                <div className="customer-card" key={customer.id}>
                  <div className="customer-card-header">
                    <div className="customer-avatar">
                      {(customer.name || "?").charAt(0).toUpperCase()}
                    </div>

                    <div>
                      <h3 className="customer-name">
                        {customer.name || "Unnamed Customer"}
                      </h3>

                      <p className="customer-id">Customer #{customer.id}</p>
                    </div>
                  </div>

                  <div className="customer-detail">
                    <span className="customer-detail-icon">✉️</span>

                    <div>
                      <span className="customer-detail-label">Email</span>
                      {customer.email || "Not provided"}
                    </div>
                  </div>

                  <div className="customer-detail">
                    <span className="customer-detail-icon">📞</span>

                    <div>
                      <span className="customer-detail-label">Phone</span>
                      {customer.phone || "Not provided"}
                    </div>
                  </div>
                </div>
              ))}
            </div>
          )}

          {/* Table View */}
          {viewMode === "table" && (
            <div className="customers-table-wrapper">
              <table className="customers-table">
                <thead>
                  <tr>
                    <th>Customer ID</th>
                    <th>Name</th>
                    <th>Email</th>
                    <th>Phone</th>
                  </tr>
                </thead>

                <tbody>
                  {customers.map((customer) => (
                    <tr key={customer.id}>
                      <td className="customers-table-id">#{customer.id}</td>

                      <td className="customers-table-name">
                        {customer.name || "Unnamed Customer"}
                      </td>

                      <td>{customer.email || "Not provided"}</td>

                      <td>{customer.phone || "Not provided"}</td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          )}
        </>
      )}
    </div>
  );
}

export default Customers;
