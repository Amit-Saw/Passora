import { Navigate, Route, Routes } from "react-router-dom";

import { AppLayout } from "../components/layout/AppLayout";
import { AdminRoute } from "../components/layout/AdminRoute";
import { ProtectedRoute } from "../components/layout/ProtectedRoute";
import { LoginPage } from "../features/auth/LoginPage";
import { RegisterPage } from "../features/auth/RegisterPage";
import { BookingConfirmationPage } from "../features/bookings/BookingConfirmationPage";
import { EventDetailsPage } from "../features/bookings/EventDetailsPage";
import { EventDiscoveryPage } from "../features/events/EventDiscoveryPage";
import { FeaturePage } from "../pages/FeaturePage";
import { ForbiddenPage } from "../pages/ForbiddenPage";
import { LandingPage } from "../pages/LandingPage";
import { NotFoundPage } from "../pages/NotFoundPage";

export function AppRoutes() {
  return (
    <Routes>
      <Route element={<AppLayout />}>
        <Route index element={<LandingPage />} />
        <Route path="login" element={<LoginPage />} />
        <Route path="register" element={<RegisterPage />} />
        <Route element={<ProtectedRoute />}>
          <Route path="events" element={<EventDiscoveryPage />} />
          <Route path="events/:eventId" element={<EventDetailsPage />} />
          <Route
            path="bookings/confirmation/:bookingId"
            element={<BookingConfirmationPage />}
          />
          <Route
            path="my-bookings"
            element={
              <FeaturePage
                title="My bookings"
                description="Your booking history will appear here."
              />
            }
          />
        </Route>
        <Route element={<AdminRoute />}>
          <Route path="admin" element={<NavigateToAdminEvents />} />
          <Route
            path="admin/events"
            element={
              <FeaturePage
                title="Manage events"
                description="Event management tools will appear here."
              />
            }
          />
        </Route>
        <Route path="403" element={<ForbiddenPage />} />
        <Route path="*" element={<NotFoundPage />} />
      </Route>
    </Routes>
  );
}

function NavigateToAdminEvents() {
  return <Navigate to="/admin/events" replace />;
}
