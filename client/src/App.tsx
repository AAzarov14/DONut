import { Outlet } from "react-router"
import Header from "./components/layout/Header"
import Sidebar from "./components/layout/Sidebar"
import Footer from "./components/layout/Footer"

function App() {
  
  return (
    <>
      <Header />
      <Sidebar />
      <main className="flex-1 min-h-screen max-w-350 m-auto">
        <Outlet />
      </main>
      <Footer />
    </>
  )
}

export default App
