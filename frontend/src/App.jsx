import { useEffect, useState } from 'react';
import './App.css';
import Products  from './components/Products';
import Customers from './components/Customers';
import Sales from './components/Sales';
import Inventory from './components/Inventory';

function App() {

  const [activePage, setActivePage] = useState('dashboard');
  const [products, setProducts] = useState([]);
  const [loading, setloadng] = useState(true);
  const [error, setError] = useState('');
  const [customers, setCustomers] = useState([]);
  const [saleSummary, setSaleSummary] = useState(null);

  useEffect(() => {
    fetch('http://127.0.0.1:8000/products')
    .then((response) =>{
      if (!response.ok) {
        throw new Error ('Failed to load products');
      }

      return response.json();
    })
    .then((data) => {
      setProducts(data.products);
      setloadng(false);
    })
    .catch((err) => {
      setError(err.message);
      setloadng(false);
    });
  }, []);

  useEffect(() => {
    fetch('http://127.0.0.1:8000/customers')
      .then((response) => {
        if (!response.ok) {
          throw new Error('Failed to load customers');
        }

        return response.json();
      })
      .then((data) => {
        setCustomers(data.customers);
      })
      .catch((err) => {
        console.error('Customer fetch error:', err);
      })
  }, []);

  useEffect(() => {
    fetch('http://127.0.0.1:8000/reports/sales-summary')
      .then((response) => {
        if (!response.ok) {
          throw new Error('Failed to load sales summmary');
        }

        return response.json();
      })
      .then((data) => {
        setSaleSummary(data);
      })
      .catch((err) => {
        console.error('Sales summary fetch error:', err);
      })
  }, []);

  return (
    <div className="app">
      <aside className="sidebar">
        <h2>AI ERP</h2>

        <nav>
          <a
  href="#dashboard"
  className={activePage === 'dashboard' ? 'active' : ''}
  onClick={(e) => {
    e.preventDefault();
    setActivePage('dashboard');
  }}
>
  Dashboard
</a>

<a
  href="#products"
  className={activePage === 'products' ? 'active' : ''}
  onClick={(e) => {
    e.preventDefault();
    setActivePage('products');
  }}
>
  Products
</a>

<a
  href="#customers"
  className={activePage === 'customers' ? 'active' : ''}
  onClick={(e) => {
    e.preventDefault();
    setActivePage('customers');
  }}
>
  Customers
</a>
<a
  href="#sales"
  className={activePage === 'sales' ? 'active' : ''}
  onClick={(e) => {
    e.preventDefault();
    setActivePage('sales');
  }}
>
  Sales
</a>
<a
  href="#inventory"
  className={activePage === 'inventory' ? 'active' : ''}
  onClick={(e) => {
    e.preventDefault();
    setActivePage('inventory');
  }}
>
  Inventory
</a>
<a href="#ai-assistant" onClick={(e) => e.preventDefault()}>AI Assistant</a>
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

      {activePage === 'dashboard' && (
        <section className="dashboard" id="dashboard">
          <h2>Dashboard Overview</h2>

          <div className="cards">
            <div className="card">
              <p>Total Sales</p>
              <h3>
                {saleSummary
                ? `Rs. ${saleSummary.total_revenue.toLocaleString('en-IN')}`
                : 'Loading...'}
              </h3>
              <span>
                {saleSummary
                ? `${saleSummary.total_sales} sales transactions`
                : 'Sales revenue'}
              </span>
            </div>

            <div className="card">
  <p>Total Products</p>
  <h3>
    {loading ? 'Loading...' : error ? 'Unavailable' : products.length}
  </h3>
  <span>
    {error ? error : 'Products in inventory'}
  </span>
</div>

            <div className="card">
              <p>Total Customers</p>
              <h3>{customers.length}</h3>
              <span>Registered customers</span>
            </div>

            <div className="card">
              <p>AI Assistant</p>
              <h3>Ready to help</h3>
              <span>Business insights coming soon</span>
            </div>
          </div>

          <div className='ai-pannel' id='ai-assistant'>
            <h2>AI Business Assistant</h2>
            <p>
              Ask questions about your sales, products, and inventory.
            </p>

            <div className='chat-messages'>
              <div className='assistant-message'>
                Hello! I'm your AI ERP Assistant. How can I help you today?
              </div>
            </div>

            <div className='chatinput'>
              <input
              type='text'
              placeholder='Ask about your business...'
              />
              <button disabled>Send</button>
            </div>

            <span className='coming-soon'>
              Chat functionality will be connected next.
            </span>
          </div>

          <div className="welcome-panel">
            <h2>Your business, in one place.</h2>
            <p>
              Manage products, customers, sales, and inventory
              from your AI ERP Assistant.
            </p>
          </div>
        </section>
      )}

    {activePage === 'products' && (
      <section id='products' className='products-section'>
        <Products />
      </section>
    )}

    {activePage === 'customers' && (
  <section id="customers" className="products-section">
    <Customers />
  </section>
)}

{activePage === 'sales' && (
  <section id="sales" className="products-section">
    <Sales />
  </section>
)}

{activePage === 'inventory' && (
  <section id="inventory" className="products-section">
    <Inventory />
  </section>
)}
      </main>
    </div>
  );
}

export default App;