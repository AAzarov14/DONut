import { Link } from "react-router"
import { Donut, Menu, Phone } from "lucide-react"
import FillSquareBtn from "../shared/FillSquareBtn"
import useGlobalStore from "@/stores/GlobalStore"

const Header = () => {
  const toggleSidebar = useGlobalStore(state => state.toggleSidebar);

  return (
    <header className="z-50 backdrop-blur-md bg-bg/80 sticky top-0 border-b border-fg">
      <div className="max-w-350 m-auto flex gap-3 items-center p-3">
        <FillSquareBtn onClick={toggleSidebar}>
          <Menu />
        </FillSquareBtn>
        <Link to='/' className="ml-auto sm:ml-0 text-xl rounded-xl font-norilsk h-full p-2 bg-text text-bg flex items-center">
          D<Donut />nut
        </Link>
        <div className="hidden sm:flex gap-2 items-center ml-auto">
          <Phone />
          <span className="flex flex-col">
            +7 (999) 888 77 66
          </span>
        </div>
      </div>
    </header>
  )
}

export default Header