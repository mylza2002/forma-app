import { lazy, Suspense } from "react";
import { useQuery } from "@tanstack/react-query";
import { readiness } from "../api/client";
import { Failure, Loading } from "../shared/ui";

const Workspace = lazy(() => import("../features/navigation/Workspace"));
import { roles, destinations } from "./routes";
export function App() {
  const role = roles.find(
    (item) =>
      item.path === location.pathname ||
      item.sections.some((label) => destinations[label] === location.pathname),
  );
  const query = useQuery({
    queryKey: ["ready"],
    queryFn: ({ signal }) => readiness(signal),
    retry: false,
  });
  if (role)
    return (
      <Suspense fallback={<Loading />}>
        {query.isPending ? (
          <Loading />
        ) : query.isError ? (
          <Failure error={query.error} retry={() => void query.refetch()} />
        ) : (
          <Workspace role={role} />
        )}
      </Suspense>
    );
  return (
    <main className="login">
      <section className="intro">
        <div className="logo">FORMA</div>
        <h1>Tu entrenamiento, en un solo lugar</h1>
        <p className="opacity-80">
          Rutinas, registros de series y plan nutricional, siempre al día entre
          tú y tu entrenador.
        </p>
      </section>
      <section className="access">
        <h2>Acceso de demostración</h2>
        {query.isPending ? (
          <Loading />
        ) : query.isError ? (
          <Failure error={query.error} retry={() => void query.refetch()} />
        ) : (
          <nav aria-label="Acceso de demostración" className="grid gap-2">
            {roles.map((item) => (
              <a key={item.path} className="btn" href={item.path}>
                Entrar como {item.name.toLowerCase()}
              </a>
            ))}
          </nav>
        )}
      </section>
    </main>
  );
}
