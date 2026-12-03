import Skeleton from "@/components/shared/Skeleton";
import { apiV1, BACKEND_URL } from "@/lib/api"
import { useQuery } from "@tanstack/react-query"
import { ExternalLink, Megaphone, Newspaper } from "lucide-react";
import { Link } from "react-router";

interface Post {
  id: number;
  created_at: string;
  title: string;
  photo: string;
  content: string;
  actions: string;
}

const News = () => {
  const { data, isError, isPending } = useQuery({
    queryKey: ["news"],
    queryFn: async () => {
      const res = await apiV1.get<Post[]>("news?limit=3").json();

      return res;
    }
  })

  return (
    <section className="m-3 min-h-48 grid md:grid-cols-12 gap-3 border-t-2">
      <div className="flex sm:items-center gap-2 h-min relative col-span-4 flex-col sm:flex-row">
        <span className="bg-text text-bg p-2 flex gap-2 rounded-b-xl w-fit">
          <h1 className="font-norilsk">01</h1>
          <Megaphone />
        </span>
        <h1 className="text-2xl">Новости и события</h1>
      </div>
      <div className="flex flex-col col-span-8">
        {isError && <h2 className="opacity-50 text-center text-lg flex-1">Не удалось загрузить новости</h2>}
        {isPending && <>{[...Array(3)].map(() => <Skeleton className="h-16 mt-2" />)}</>}
        {!isPending && !isError && (data?.length ? (
          <>
            {data.map((post) => (
              <Link to={post.actions ?? "/news"} className="group h-full w-full border-l-2 p-3 flex gap-3 hover:bg-fg/20 transition-colors relative">
                {post.photo ? (
                  <img 
                  alt="Фото новости" 
                  className="h-16 aspect-square rounded-4xl shadow-lg object-cover grayscale sepia-40 brightness-75 hover:rounded-md hover:sepia-0 hover:grayscale-0 hover:brightness-100 hover:scale-110 transition-all"
                  src={BACKEND_URL+post.photo} 
                  />
                )
                :
                (
                  <div className="h-16 aspect-square rounded-4xl shadow-lg flex items-center justify-center"><Newspaper /></div>
                )
                }
                <div className="flex flex-col">
                  <span className="text-xs">{new Date(post.created_at).toLocaleDateString("ru-RU")}</span>
                  <h1 className="text-left text-2xl">{post.title}</h1>
                  <p className="col-span-2 text-left mt-auto">{post.content}</p>
                </div>
                <div className="rounded-b-xl h-fit origin-top duration-300 transition-all opacity-0 scale-y-0 group-hover:opacity-100 group-hover:scale-y-100 px-8 bg-text text-bg flex items-center gap-2 justify-between absolute right-2 top-0">
                  <span className="text-lg">Читать больше</span>
                  <ExternalLink />
                </div>
              </Link>
            ))}
          </>
        )
        :
        (
          <h2 className="opacity-50 text-center text-lg flex-1">Новостей еще нет</h2>
        )
        )}
      </div>
    </section>
  )
}

export default News