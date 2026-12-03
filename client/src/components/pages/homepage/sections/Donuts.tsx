import Skeleton from "@/components/shared/Skeleton";
import { apiV1, BACKEND_URL } from "@/lib/api"
import type { Donut } from "@/types";
import { useQuery } from "@tanstack/react-query"
import { Camera, DonutIcon, ShoppingCartPlus } from "lucide-react";
import { Link } from "react-router";

const Donuts = () => {
  const { data, isPending, isError } = useQuery({
    queryKey: ["donuts"],
    queryFn: async () => {
      const res = await apiV1.get<Donut[]>("donuts?limit=4").json();

      return res;
    }
  })

  return (
    <section className="m-3 border-t-2 flex flex-col gap-3">
      <div className="flex sm:items-center gap-2 h-min relative col-span-4 flex-col sm:flex-row">
        <span className="bg-text text-bg p-2 flex gap-2 rounded-b-xl w-fit">
          <h1 className="font-norilsk">02</h1>
          <DonutIcon />
        </span>
        <h1 className="text-2xl">Наша продукция</h1>
      </div>
      <div className="grid sm:grid-cols-2 md:grid-cols-4 gap-3">
        {isError && <h2 className="opacity-50 text-center text-lg flex-1">Не удалось загрузить пончики</h2>}
        {isPending && <>{[...Array(3)].map(() => <Skeleton className="h-16 mt-2" />)}</>}
        {!isPending && !isError && (data?.length ? (
          <>
            {data.map((donut) => (
              <div className="rounded-xl shadow-md overflow-hidden flex flex-col">
                <Link to={"/donut/"+donut.id}>
                  {donut.photo ? (
                    <img alt="Фото пончика" className="w-full aspect-square object-cover" src={BACKEND_URL+donut.photo} />
                  )
                  :
                  (
                    <div className="w-full aspect-square flex flex-col items-center justify-center bg-fg/50">
                      <Camera size="64" />
                      <span>фото печется...</span>
                    </div>
                  )
                  }
                </Link>
                <div className="m-3 flex flex-col gap-2 flex-1">
                  <h2 className="text-xl font-semibold">{donut.name}</h2>
                  <p className="line-clamp-2">{donut.desc}</p>
                  <p className="mt-auto text-xl">{donut.price} <span className="text-sm">руб. / кг</span></p>
                  <div className="flex gap-3 items-center">
                    <Link to={"/donut/"+donut.id} className="flex-1 rounded-md p-2 bg-text text-bg cursor-pointer text-center">
                      Подробнее
                    </Link>
                    <button className="flex-1 h-full flex items-center justify-center bg-accent rounded-md cursor-pointer">
                      <ShoppingCartPlus />
                    </button>
                  </div>
                </div>
              </div>
            ))}
          </>
        )
        :
        (
          <h2 className="opacity-50 text-center text-lg flex-1">Пончиков еще нет</h2>
        )
        )}
      </div>
    </section>
  )
}

export default Donuts