import { useEffect, useState } from "react";
import {
  Package,
  Boxes,
  AlertTriangle,
  XCircle,
  Search,
  RefreshCw,
} from "lucide-react";
import "./Inventory.css";

function Inventory() {
  const [inventory, setInventory] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");
  const [searchTerm, setSearchTerm] = useState("");
  const [filter, setFilter] = useState("all");

  const fetchInventory = async () => {
    try {
      setLoading(true);
      setError("");

      const response = await fetch("http://127.0.0.1:8000/products");

      if (!response.ok) {
        throw new Error("Failed to load inventory");
      }

      const data = await response.json();
      setInventory(data.products || []);
    } catch (err) {
      setError(err.message || "Something went wrong");
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchInventory();
  }, []);

  const totalProducts = inventory.length;

  const totalStock = inventory.reduce(
    (total, product) => total + Number(product.stock_quantity || 0),
    0,
  );

  const lowStockCount = inventory.filter(
    (product) =>
      Number(product.stock_quantity) > 0 &&
      Number(product.stock_quantity) <= 10,
  ).length;

  const outOfStockCount = inventory.filter(
    (product) => Number(product.stock_quantity) <= 0,
  ).length;

  const filteredInventory = inventory.filter((product) => {
    const quantity = Number(product.stock_quantity || 0);

    const matchesSearch =
      product.name.toLowerCase().includes(searchTerm.toLowerCase()) ||
      product.sku.toLowerCase().includes(searchTerm.toLowerCase());

    const matchesFilter =
      filter === "all" ||
      (filter === "in-stock" && quantity > 10) ||
      (filter === "low-stock" && quantity > 0 && quantity <= 10) ||
      (filter === "out-of-stock" && quantity <= 0);

    return matchesSearch && matchesFilter;
  });

  const getStockStatus = (quantity) => {
    if (quantity <= 0) {
      return { label: "Out of Stock", className: "out" };
    }

    if (quantity <= 10) {
      return { label: "Low Stock", className: "low" };
    }

    return { label: "In Stock", className: "available" };
  };

  if (loading) {
    return (
      <div className="inventory-message">
        <RefreshCw size={22} className="inventory-spinner" />
        <p>Loading inventory...</p>
      </div>
    );
  }

  if (error) {
    return (
      <div className="inventory-message inventory-error">
        <AlertTriangle size={24} />
        <p>{error}</p>
        <button onClick={fetchInventory}>Try Again</button>
      </div>
    );
  }

  return (
    <div className="inventory-page">
      <div className="inventory-header">
        <div>
          <h2>Inventory Management</h2>
          <p>Monitor and manage your current product stock levels.</p>
        </div>

        <button className="inventory-refresh" onClick={fetchInventory}>
          <RefreshCw size={17} />
          Refresh
        </button>
      </div>

      <div className="inventory-summary">
        <div className="inventory-card">
          <div className="inventory-icon total-icon">
            <Package size={22} />
          </div>
          <div>
            <p>Total Products</p>
            <h3>{totalProducts}</h3>
          </div>
        </div>

        <div className="inventory-card">
          <div className="inventory-icon stock-icon">
            <Boxes size={22} />
          </div>
          <div>
            <p>Total Stock Units</p>
            <h3>{totalStock}</h3>
          </div>
        </div>

        <div className="inventory-card">
          <div className="inventory-icon low-icon">
            <AlertTriangle size={22} />
          </div>
          <div>
            <p>Low Stock</p>
            <h3>{lowStockCount}</h3>
          </div>
        </div>

        <div className="inventory-card">
          <div className="inventory-icon out-icon">
            <XCircle size={22} />
          </div>
          <div>
            <p>Out of Stock</p>
            <h3>{outOfStockCount}</h3>
          </div>
        </div>
      </div>

      <div className="inventory-table-card">
        <div className="inventory-table-header">
          <div>
            <h3>Stock Overview</h3>
            <p>View the availability of all your products.</p>
          </div>

          <div className="inventory-search">
            <Search size={18} />
            <input
              type="text"
              placeholder="Search product or SKU..."
              value={searchTerm}
              onChange={(e) => setSearchTerm(e.target.value)}
            />
          </div>
        </div>

        <div className="inventory-filters">
          <button
            className={filter === "all" ? "active" : ""}
            onClick={() => setFilter("all")}
          >
            All Products
          </button>

          <button
            className={filter === "in-stock" ? "active" : ""}
            onClick={() => setFilter("in-stock")}
          >
            In Stock
          </button>

          <button
            className={filter === "low-stock" ? "active" : ""}
            onClick={() => setFilter("low-stock")}
          >
            Low Stock
          </button>

          <button
            className={filter === "out-of-stock" ? "active" : ""}
            onClick={() => setFilter("out-of-stock")}
          >
            Out of Stock
          </button>
        </div>

        <div className="inventory-table-wrapper">
          <table className="inventory-table">
            <thead>
              <tr>
                <th>Product</th>
                <th>SKU</th>
                <th>Stock Quantity</th>
                <th>Stock Level</th>
                <th>Status</th>
              </tr>
            </thead>

            <tbody>
              {filteredInventory.length > 0 ? (
                filteredInventory.map((product) => {
                  const quantity = Number(product.stock_quantity || 0);
                  const status = getStockStatus(quantity);

                  return (
                    <tr key={product.id}>
                      <td>
                        <div className="inventory-product">
                          <div className="product-box-icon">
                            <Package size={19} />
                          </div>
                          <span>{product.name}</span>
                        </div>
                      </td>

                      <td>{product.sku}</td>

                      <td>
                        <strong>{quantity}</strong> units
                      </td>

                      <td>
                        <div className="stock-level">
                          <div className="stock-level-track">
                            <div
                              className={`stock-level-fill ${status.className}`}
                              style={{
                                width: `${Math.min(quantity, 100)}%`,
                              }}
                            />
                          </div>
                        </div>
                      </td>

                      <td>
                        <span className={`stock-status ${status.className}`}>
                          {status.label}
                        </span>
                      </td>
                    </tr>
                  );
                })
              ) : (
                <tr>
                  <td colSpan="5" className="inventory-empty">
                    No products found.
                  </td>
                </tr>
              )}
            </tbody>
          </table>
        </div>

        <div className="inventory-footer">
          Showing {filteredInventory.length} of {totalProducts} products
        </div>
      </div>
    </div>
  );
}

export default Inventory;
