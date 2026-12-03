import { navs } from "@/config"
import useGlobalStore from "@/stores/GlobalStore"
import { cn } from "@/utils"
import { AnimatePresence, motion } from "framer-motion"
import { LogIn, LogOut, Phone, X } from "lucide-react"
import { Link, NavLink, useNavigate } from "react-router"

const Sidebar = () => {
  const isSidebarOpen = useGlobalStore(state => state.isSidebarOpen);
  const toggleSidebar = useGlobalStore(state => state.toggleSidebar);
  const navigate = useNavigate();

  const isLoggedIn = !!localStorage.getItem("token");

  const visibleNavs = isLoggedIn
    ? navs
    : navs.filter((nav) => nav.url !== "/orders");

  const logout = () => {
    localStorage.removeItem("token");
    toggleSidebar();
    navigate("/");
  };

  return (
    <AnimatePresence>
      {isSidebarOpen && (
        <>
          <motion.div
            key="bg"
            className="bg-black/30 fixed inset-0 z-50"
            initial={{ opacity: 0 }}
            animate={{ opacity: 1 }}
            exit={{ opacity: 0 }}
            onClick={toggleSidebar}
          />
          <motion.aside
            key="sidebar"
            className="fixed z-50 top-0 bottom-0 left-0 max-w-fit bg-bg p-4 flex flex-col gap-4"
            initial={{ opacity: 0, x: -50 }}
            animate={{ opacity: 1, x: 0 }}
            exit={{ opacity: 0, x: -50 }}
            transition={{ type: "spring", damping: 20 }}
          >
            <button className="p-2 border rounded-xl flex items-center justify-center cursor-pointer" onClick={toggleSidebar}>
              <X />
            </button>
            <nav className="flex flex-col">
              {visibleNavs.map((nav, index) => (
                <NavLink
                  to={nav.url}
                  key={index}
                  className={({ isActive }) => cn("flex gap-2 items-center p-2 justify-between relative group rounded-xl overflow-hidden", isActive && "underline")}
                >
                  <nav.Ico />
                  <span>{nav.title}</span>
                  <div className="bg-fg absolute inset-0 right-full group-hover:right-0 transition-all duration-300 -z-1" />
                </NavLink>
              ))}
            </nav>
            <div className="flex flex-col gap-2 mt-auto">
              {isLoggedIn ? (
                <button
                  onClick={logout}
                  className="flex gap-2 items-center p-2 rounded-xl border border-fg cursor-pointer"
                >
                  <LogOut />
                  <span>Выйти</span>
                </button>
              ) : (
                <Link
                  to="/login"
                  onClick={toggleSidebar}
                  className="flex gap-2 items-center p-2 rounded-xl border border-fg cursor-pointer"
                >
                  <LogIn />
                  <span>Войти</span>
                </Link>
              )}
              <span className="flex gap-2 items-center p-1 px-2 justify-between">
                <Phone />
                <span className="flex flex-col">
                  +7 (999) 888 77 66
                </span>
              </span>
            </div>
          </motion.aside>
        </>
      )}
    </AnimatePresence>
  )
}

export default Sidebar