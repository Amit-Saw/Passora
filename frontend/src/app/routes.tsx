import { Navigate, Route, Routes } from "react-router-dom";

import { AppLayout } from "../components/layout/AppLayout";
import { AdminRoute } from "../components/layout/AdminRoute";
import { ProtectedRoute } from "../components/layout/ProtectedRoute";
import { LoginPage } from "../features/auth/LoginPage";
import { RegisterPage } from "../features/auth/RegisterPage";
import { AdminEventsPage } from "../features/admin/AdminEventsPage";
import { AdminLayout } from "../features/admin/AdminLayout";
import { EventEditorPage } from "../features/admin/EventEditorPage";
import { BookingConfirmationPage } from "../features/bookings/BookingConfirmationPage";
import { EventDetailsPage } from "../features/bookings/EventDetailsPage";
import { MyBookingsPage } from "../features/bookings/MyBookingsPage";
import { EventDiscoveryPage } from "../features/events/EventDiscoveryPage";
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
          <Route path="my-bookings" element={<MyBookingsPage />} />
        </Route>
        <Route element={<AdminRoute />}>
          <Route element={<AdminLayout />}>
            <Route path="admin" element={<NavigateToAdminEvents />} />
            <Route path="admin/events" element={<AdminEventsPage />} />
            <Route path="admin/events/new" element={<EventEditorPage />} />
            <Route
              path="admin/events/:eventId/edit"
              element={<EventEditorPage />}
            />
          </Route>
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
