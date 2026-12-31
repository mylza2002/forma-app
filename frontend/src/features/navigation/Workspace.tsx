import { destinations } from "../../app/routes";
import type { roles } from "../../app/routes";
import { Empty } from "../../shared/ui";

export default function Workspace({ role }: { role: (typeof roles)[number] }) {
  const section =
    role.sections.find((label) => destinations[label] === location.pathname) ??
    role.title;
  return (
    <>
      <header className="nav">
        <a href="/" className="logo">
          FORMA
        </a>
        <div className="flex items-center gap-2">
          <span>{role.name}</span>
          <span aria-hidden="true">🔔</span>
          <a
            href="/"
            aria-label="Volver a los accesos de demostración"
            className="avatar"
          >
            {role.name === "Superadmin" ? "SA" : role.name[0]}
          </a>
        </div>
      </header>
      <main className="workspace">
        <h1>{role.title}</h1>
        {role.sections.length > 0 && (
          <nav aria-label={role.title} className="tabs">
            {role.sections.map((label) => (
              <a
                key={label}
                href={destinations[label]}
                aria-current={section === label ? "page" : undefined}
              >
                {label}
              </a>
            ))}
          </nav>
        )}
        <Empty>{section + " · Sin datos para mostrar"}</Empty>
      </main>
    </>
  );
}
