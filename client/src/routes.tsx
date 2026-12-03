import { createBrowserRouter, redirect } from "react-router";
import App from "./App";
import Homepage from "./components/pages/homepage/Homepage";
import NotFound from "./components/pages/NotFound";
import DonutPage from "./components/pages/donut/DonutPage";
import DonutsPage from "./components/pages/donuts/DonutsPage";
import OrdersPage from "./components/pages/orders/OrdersPage";
import LoginPage from "./components/pages/auth/LoginPage";
import RegisterPage from "./components/pages/auth/RegisterPage";

const router = createBrowserRouter([
  {
    path: "/",
    Component: App,
    children: [
      {
        index: true,
        Component: Homepage
      },
      {
        path: "/orders",
        Component: OrdersPage,
        middleware: [authMiddleware]
      },
      {
        path: "/donuts",
        Component: DonutsPage
      },
      {
        path: "/donut/:id",
        Component: DonutPage
      },
      {
        path: "/login",
        Component: LoginPage,
      },
      {
        path: "/register",
        Component: RegisterPage,
      },
      {
        path: "*",
        Component: NotFound
      },
    ]
  }
])

export default router;

function authMiddleware(){
  const token = localStorage.getItem("token");

  if (!token){
    throw redirect("/");
  }
};