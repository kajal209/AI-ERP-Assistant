import { useEffect, useState } from "react";
import "./Sales.css";

function Sales() {
  const [sales, setSales] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  useEffect(() => {
    fetch("http://127.0.0.1:8000/sales")
      .then((response) => {
        if (!response.ok) {
          throw new Error("Failed to load sales");
        }
        return response.json();
      })
      .then((data) => {
        setSales(data.sales || []);
        setError("");
      })
      .catch((err) => {
        setError(err.message);
      })
      .finally(() => {
        setLoading(false);
      });
  }, []);

  const totalRevenue = sales.reduce(
    (total, sale) => total + Number(sale.total_amount || 0),
    0,
  );

  if (loading) {
    return <p className="sales-message">Loading sales...</p>;
  }

  if (error) {
    return <p className="sales-message sales-error">Error: {error}</p>;
  }

  return (
    <div className="sales-page">
      <div className="sales-header">
        <h2>Sales</h2>
        <p className="sales-subtitle">
          View and monitor your business sales transactions.
        </p>
      </div>

      <div className="sales-summary">
        <div>
          <p className="sales-summary-label">Total Revenue</p>
          <h3 className="sales-summary-value">
            Rs. {totalRevenue.toLocaleString("en-IN")}
          </h3>
        </div>

        <div>
          <p className="sales-summary-label">Total Transactions</p>
          <h3 className="sales-summary-value">{sales.length}</h3>
        </div>
      </div>

      <div className="sales-table-card">
        {sales.length === 0 ? (
          <div className="sales-empty-state">
            <h3>No sales yet</h3>
            <p>Your sales transactions will appear here.</p>
          </div>
        ) : (
          <table className="sales-table">
            <thead>
              <tr>
                <th>Sale ID</th>
                <th>Customer</th>
                <th>Date</th>
                <th>Total Amount</th>
              </tr>
            </thead>

            <tbody>
              {sales.map((sale) => (
                <tr key={sale.id ?? sale.sale_id}>
                  <td>
                    <span className="sale-id-badge">
                      #{sale.sale_id ?? sale.id}
                    </span>
                  </td>
                  <td>
                    {sale.customer_name || `Customer #${sale.customer_id}`}
                  </td>
                  <td>
                    {sale.sale_date
                      ? new Date(sale.sale_date).toLocaleDateString()
                      : "—"}
                  </td>
                  <td className="sale-amount">
                    Rs. {Number(sale.total_amount || 0).toLocaleString("en-IN")}
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        )}
      </div>
    </div>
  );
}

export default Sales;
