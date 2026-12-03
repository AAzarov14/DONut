import { Box, Donut, Home, ShoppingCart } from "lucide-react";

export const navs = [
  {
    title: "Главная",
    url: "/",
    Ico: Home
  },
  {
    title: "Каталог",
    url: "/catalog",
    Ico: Donut
  },
  {
    title: "Корзина",
    url: "/cart",
    Ico: ShoppingCart
  },
  {
    title: "Заказы",
    url: "/orders",
    Ico: Box
  },
]