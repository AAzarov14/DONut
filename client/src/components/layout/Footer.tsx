const Footer = () => {
  return (
    <footer className="bg-text text-bg w-full">
      <div className="max-w-350 mx-auto p-3 grid grid-cols-2 items-center relative overflow-hidden min-h-32">
        <span className="text-9xl absolute left-0 bottom-0 text-fg/5 font-norilsk" aria-hidden>
          DONut
        </span>
        <div>
          <h1 className="font-norilsk text-xl">DONut™®©</h1>
          <span>ООО "Yeah" 2026. Права не защищены (ваши тоже)</span>
        </div>
      </div>
    </footer>
  )
}

export default Footer