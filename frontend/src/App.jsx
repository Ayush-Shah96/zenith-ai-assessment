import { Routes, Route } from "react-router-dom";

import PrivateRoute from "./router/PrivateRoute";
import AppShell from "./layouts/AppShell";

import LoginPage from "./pages/LoginPage";
import DashboardPage from "./pages/DashboardPage";
import ResourcePage from "./pages/ResourcePage";
import CopilotPage from "./pages/CopilotPage";
import KnowledgePage from "./pages/KnowledgePage";
import PlaceholderPage from "./pages/PlaceholderPage";


export default function App() {
  return (
    <Routes>

      <Route
        path="/login"
        element={<LoginPage />}
      />


      <Route
        path="*"
        element={
          <PrivateRoute>
            <AppShell>

              <Routes>

                <Route
                  path="/"
                  element={<DashboardPage />}
                />

                <Route
                  path="/copilot"
                  element={<CopilotPage />}
                />

                <Route
                  path="/products"
                  element={
                    <ResourcePage
                      type="products"
                    />
                  }
                />

                <Route
                  path="/prices"
                  element={
                    <ResourcePage
                      type="prices"
                    />
                  }
                />

                <Route
                  path="/inventory"
                  element={
                    <ResourcePage
                      type="inventory"
                    />
                  }
                />

                <Route
                  path="/customers"
                  element={
                    <ResourcePage
                      type="customers"
                    />
                  }
                />

                <Route
                  path="/quotes"
                  element={
                    <PlaceholderPage
                      type="quotes"
                    />
                  }
                />

                <Route
                  path="/activities"
                  element={
                    <PlaceholderPage
                      type="activities"
                    />
                  }
                />

                <Route
                  path="/knowledge"
                  element={
                    <KnowledgePage />
                  }
                />

                <Route
                  path="/analytics"
                  element={
                    <PlaceholderPage
                      type="analytics"
                    />
                  }
                />

                <Route
                  path="/employees"
                  element={
                    <PlaceholderPage
                      type="employees"
                    />
                  }
                />

                <Route
                  path="/settings"
                  element={
                    <PlaceholderPage
                      type="settings"
                    />
                  }
                />

              </Routes>

            </AppShell>
          </PrivateRoute>
        }
      />

    </Routes>
  );
}