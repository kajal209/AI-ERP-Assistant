import { useEffect, useState } from 'react';

function Inventory() {
  const [inventory, setInventory] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');

  useEffect(() => {
    fetch('http://127.0.0.1:8000/products')
      .then((response) => {
        if (!response.ok) {
          throw new Error('Failed to load inventory');
        }

        return response.json();
      })
      .then((data) => {
        setInventory(data.products);
        setLoading(false);
      })
      .catch((err) => {
        setError(err.message);
        setLoading(false);
      });
  }, []);

  if (loading) {
    return <p>Loading inventory...</p>;
  }

  if (error) {
    return <p>Error: {error}</p>;
  }

  const lowStockCount = inventory.filter(
    (product) => product.stock_quantity <= 10
  ).length;

  return (
    <div>
      <h2>Inventory</h2>
      <p>Monitor your current product stock levels.</p>

      <div className="inventory-summary">
        <div>
          <h3>{inventory.length}</h3>
          <p>Total Products</p>
        </div>

        <div>
          <h3>{lowStockCount}</h3>
          <p>Low-Stock Products</p>
        </div>
      </div>

      <div className="inventory-table-wrapper">
        <table>
          <thead>
            <tr>
              <th>Product</th>
              <th>SKU</th>
              <th>Stock Quantity</th>
              <th>Status</th>
            </tr>
          </thead>

          <tbody>
            {inventory.map((product) => (
              <tr key={product.id}>
                <td>{product.name}</td>
                <td>{product.sku}</td>
                <td>{product.stock_quantity}</td>
                <td>
                  <span
                    className={
                      product.stock_quantity <= 10
                        ? 'stock-status low'
                        : 'stock-status available'
                    }
                  >
                    {product.stock_quantity <= 10
                      ? 'Low Stock'
                      : 'In Stock'}
                  </span>
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </div>
  );
}

export default Inventory;