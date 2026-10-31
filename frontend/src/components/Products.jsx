import { useEffect, useState } from "react";
import "./Products.css";

function Products() {
  const [products, setProducts] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");
  const [showForm, setShowForm] = useState(false);
  const [editingProduct, setEditingProduct] = useState(null);
  const [searchTerm, setSearchTerm] = useState("");
  const [stockFilter, setStockFilter] = useState("all");

  const [newProduct, setNewProduct] = useState({
    name: "",
    sku: "",
    cost_price: "",
    selling_price: "",
    stock_quantity: "",
    description: "",
  });

  const loadProducts = async () => {
    try {
      const response = await fetch("http://127.0.0.1:8000/products");

      if (!response.ok) {
        throw new Error("Failed to load products");
      }

      const data = await response.json();
      setProducts(data.products);
      setError("");
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    loadProducts();
  }, []);

  const filteredProducts = products.filter((product) => {
    const search = searchTerm.toLowerCase();

    const matchesSearch =
      product.name.toLowerCase().includes(search) ||
      product.sku.toLowerCase().includes(search);

    const stock = Number(product.stock_quantity);

    const matchesStock =
      stockFilter === "all" ||
      (stockFilter === "in-stock" && stock > 5) ||
      (stockFilter === "low-stock" && stock > 0 && stock <= 5) ||
      (stockFilter === "out-of-stock" && stock <= 0);

    return matchesSearch && matchesStock;
  });

  if (loading) {
    return <p>Loading products...</p>;
  }

  if (error) {
    return <p>Error: {error}</p>;
  }

  return (
    <div className="products-page">
      <div className="products-header">
        <div>
          <h2>Products</h2>
          <p className="products-subtitle">
            Manage and monitor your business inventory.
          </p>
        </div>

        <button
          className="products-add-button"
          onClick={() => {
            setEditingProduct(null);
            setNewProduct({
              name: "",
              sku: "",
              cost_price: "",
              selling_price: "",
              stock_quantity: "",
              description: "",
            });
            setShowForm(!showForm);
          }}
        >
          + Add Product
        </button>
      </div>

      <div className="inventory-stats">
        <div className="inventory-stat-card">
          <div className="inventory-stat-icon blue">📦</div>
          <div>
            <p>Total Products</p>
            <h3>{products.length}</h3>
          </div>
        </div>

        <div className="inventory-stat-card">
          <div className="inventory-stat-icon green">📊</div>
          <div>
            <p>Total Units in Stock</p>
            <h3>
              {products.reduce(
                (total, product) => total + Number(product.stock_quantity || 0),
                0,
              )}
            </h3>
          </div>
        </div>

        <div className="inventory-stat-card">
          <div className="inventory-stat-icon orange">⚠️</div>
          <div>
            <p>Low Stock</p>
            <h3>
              {
                products.filter(
                  (product) =>
                    Number(product.stock_quantity) > 0 &&
                    Number(product.stock_quantity) <= 5,
                ).length
              }
            </h3>
          </div>
        </div>

        <div className="inventory-stat-card">
          <div className="inventory-stat-icon red">🚫</div>
          <div>
            <p>Out of Stock</p>
            <h3>
              {
                products.filter(
                  (product) => Number(product.stock_quantity) <= 0,
                ).length
              }
            </h3>
          </div>
        </div>
      </div>

      {showForm && (
        <div className="products-form-card">
          <h3>{editingProduct ? "Edit Product" : "Add New Product"}</h3>
          <form
            className="products-form-grid"
            onSubmit={async (e) => {
              e.preventDefault();

              try {
                const url = editingProduct
                  ? `http://127.0.0.1:8000/products/${editingProduct.id}`
                  : "http://127.0.0.1:8000/products";

                const response = await fetch(url, {
                  method: editingProduct ? "PUT" : "POST",
                  headers: {
                    "Content-Type": "application/json",
                  },
                  body: JSON.stringify({
                    ...newProduct,
                    cost_price: Number(newProduct.cost_price),
                    selling_price: Number(newProduct.selling_price),
                    stock_quantity: Number(newProduct.stock_quantity),
                  }),
                });

                const data = await response.json();

                if (!response.ok) {
                  throw new Error(
                    typeof data.detail === "string"
                      ? data.detail
                      : "Failed to save product. Please check the product details.",
                  );
                }

                await loadProducts();

                alert(
                  editingProduct
                    ? "Product updated successfully!"
                    : "Product added successfully!",
                );

                setShowForm(false);
                setEditingProduct(null);

                setNewProduct({
                  name: "",
                  sku: "",
                  cost_price: "",
                  selling_price: "",
                  stock_quantity: "",
                  description: "",
                });
              } catch (err) {
                alert(err.message);
              }
            }}
          >
            <div>
              <label>Product Name</label>
              <input
                type="text"
                name="name"
                placeholder="Enter product name"
                value={newProduct.name}
                onChange={(e) =>
                  setNewProduct({ ...newProduct, name: e.target.value })
                }
              />
            </div>

            <div>
              <label>SKU</label>
              <input
                type="text"
                name="sku"
                placeholder="Enter SKU"
                value={newProduct.sku}
                onChange={(e) =>
                  setNewProduct({ ...newProduct, sku: e.target.value })
                }
              />
            </div>

            <div>
              <label>Cost Price (Rs.)</label>
              <input
                type="text"
                name="cost_price"
                placeholder="Enter cost price"
                value={newProduct.cost_price}
                onChange={(e) =>
                  setNewProduct({ ...newProduct, cost_price: e.target.value })
                }
              />
            </div>

            <div>
              <label>Selling Price (Rs.)</label>
              <input
                type="text"
                name="selling_price"
                placeholder="Enter selling price"
                value={newProduct.selling_price}
                onChange={(e) =>
                  setNewProduct({
                    ...newProduct,
                    selling_price: e.target.value,
                  })
                }
              />
            </div>

            <div>
              <label>Stock Quantity</label>
              <input
                type="text"
                name="stock_quantity"
                placeholder="Enter stock quantity"
                value={newProduct.stock_quantity}
                onChange={(e) =>
                  setNewProduct({
                    ...newProduct,
                    stock_quantity: e.target.value,
                  })
                }
              />
            </div>

            <div>
              <label>Description</label>
              <input
                type="text"
                name="description"
                placeholder="Enter product description"
                value={newProduct.description}
                onChange={(e) =>
                  setNewProduct({ ...newProduct, description: e.target.value })
                }
              />
            </div>

            <button type="submit" className="products-save-button">
              Save Product
            </button>

            <button
              type="button"
              className="products-cancel-button"
              onClick={() => {
                setShowForm(false);
                setEditingProduct(null);
                setNewProduct({
                  name: "",
                  sku: "",
                  cost_price: "",
                  selling_price: "",
                  stock_quantity: "",
                  description: "",
                });
              }}
            >
              Cancel
            </button>
          </form>
        </div>
      )}

      <div className="products-toolbar">
        <input
          type="text"
          className="products-search"
          placeholder="Search by product name or SKU..."
          value={searchTerm}
          onChange={(e) => setSearchTerm(e.target.value)}
        />

        <select
          className="products-filter"
          value={stockFilter}
          onChange={(e) => setStockFilter(e.target.value)}
        >
          <option value="all">All Stock Statuses</option>
          <option value="in-stock">In Stock</option>
          <option value="low-stock">Low Stock</option>
          <option value="out-of-stock">Out of Stock</option>
        </select>
      </div>

      <div className="products-list"></div>

      <div className="products-list">
        {filteredProducts.length === 0 ? (
          <div className="products-empty-state">
            <div style={{ fontSize: "40px", marginBottom: "12px" }}>📦</div>
            <h3>No products yet</h3>
            <p>Add your first product to get started.</p>
          </div>
        ) : (
          filteredProducts.map((product) => {
            const stock = Number(product.stock_quantity);
            const stockClass =
              stock <= 0
                ? "out-of-stock"
                : stock <= 5
                  ? "low-stock"
                  : "in-stock";

            const stockLabel =
              stock <= 0
                ? "Out of stock"
                : stock <= 5
                  ? "Low stock"
                  : "In stock";

            return (
              <div className="product-card" key={product.id}>
                <div className="product-card-top">
                  <div className="product-icon">📦</div>
                  <span className={`product-stock ${stockClass}`}>
                    {stockLabel} · {stock}
                  </span>
                </div>

                <h3>{product.name}</h3>
                <p className="product-sku">SKU: {product.sku}</p>

                <div className="product-price-label">Selling Price</div>
                <div className="product-price">
                  Rs. {Number(product.selling_price).toLocaleString()}
                </div>

                <div className="product-card-actions">
                  <button
                    className="product-edit-button"
                    onClick={() => {
                      setEditingProduct(product);
                      setNewProduct({
                        name: product.name,
                        sku: product.sku,
                        cost_price: String(product.cost_price ?? ""),
                        selling_price: String(product.selling_price ?? ""),
                        stock_quantity: String(product.stock_quantity ?? ""),
                        description: product.description ?? "",
                      });
                      setShowForm(true);
                    }}
                  >
                    Edit
                  </button>

                  <button
                    className="product-delete-button"
                    onClick={async () => {
                      if (
                        window.confirm(
                          `Are you sure you want to delete ${product.name}?`,
                        )
                      ) {
                        try {
                          const response = await fetch(
                            `http://127.0.0.1:8000/products/${product.id}`,
                            { method: "DELETE" },
                          );

                          const data = await response.json();

                          if (!response.ok) {
                            throw new Error(
                              typeof data.detail === "string"
                                ? data.detail
                                : "Failed to delete product.",
                            );
                          }

                          await loadProducts();
                          alert("Product deleted successfully!");
                        } catch (err) {
                          alert(err.message);
                        }
                      }
                    }}
                  >
                    Delete
                  </button>
                </div>
              </div>
            );
          })
        )}
      </div>
    </div>
  );
}

export default Products;
