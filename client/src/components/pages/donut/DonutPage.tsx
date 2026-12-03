import Skeleton from "@/components/shared/Skeleton";
import { apiV1, BACKEND_URL } from "@/lib/api";
import type { Donut } from "@/types";
import { useQuery } from "@tanstack/react-query";
import { useParams } from "react-router";

const DonutPage = () => {
  const id = useParams().id;

  const { data, isPending, isError } = useQuery({
    queryKey: ["donut"],
    queryFn: async () => {
      const res = await apiV1.get<Donut>("/donuts/"+id).json();

      return res;
    }
  })

  if (isPending) return (
    <div className="grid md:grid-cols-3 gap-3 p-3">
      <Skeleton className="aspect-square rounded-xl" />
      <div>
        <>{[...Array(3)].map(() => <Skeleton className="h-16 mb-2 rounded-xl" />)}</>
      </div>
      <Skeleton className="aspect-video h-fit rounded-xl" />
    </div>
  )

  if (!data || isError) return (
    <p className="text-center">
      Ошибка получения данных пончика
    </p>
  )

  return (
    <div className="grid md:grid-cols-3 gap-3 p-3">
      <img src={BACKEND_URL+data.photo} className="aspect-square object-cover rounded-xl"/>
      <div className="flex flex-col gap-3">
        <h1 className="text-2xl font-bold">{data.name}</h1>
        <p>{data.desc}</p>
        <div className="p-2 rounded-xl border flex flex-col gap-2 divide-y divide-fg">
          {Object.entries(data.specs as Record<string, unknown>).map((item, index) => {
            if (typeof item[1] === "boolean"){
              item[1] = item[1] ? "да" : "нет"
            }

            if (item[0] === "weight_kg") item[0] = "вес кг"

            return (
            <div className="grid divide-x divide-fg grid-cols-2" key={index}>
              <span className="p-1">{item[0]}</span>
              <span className="p-1">{String(item[1])}</span>
            </div>
          )})}
        </div>
      </div>
      <button className="aspect-video">
        Корзины еще нет
      </button>
    </div>
  )
}

export default DonutPage