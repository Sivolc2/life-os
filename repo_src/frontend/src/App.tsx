/**
 * App - Main application component with routing
 * LifeOS - Personal Social Graph
 */

import { BrowserRouter, Routes, Route } from 'react-router-dom';
import Layout from './components/Layout';
import HomePage from './pages/HomePage';
import PersonPage from './pages/PersonPage';
import IngestPage from './pages/IngestPage';
import './styles/App.css';

function App() {
  return (
    <BrowserRouter>
      <Routes>
        <Route path="/" element={<Layout />}>
          <Route index element={<HomePage />} />
          <Route path="ingest" element={<IngestPage />} />
          <Route path="people/:id" element={<PersonPage />} />
        </Route>
      </Routes>
    </BrowserRouter>
  );
}

export default App;
