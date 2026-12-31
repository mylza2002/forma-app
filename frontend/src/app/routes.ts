export const roles = [
  {
    path: "/panel",
    name: "Superadmin",
    title: "Panel",
    sections: ["Panel", "Entrenadores", "Clientes", "Biblioteca"],
  },
  { path: "/agenda", name: "Entrenador", title: "Agenda", sections: [] },
  {
    path: "/mi-entrenamiento",
    name: "Cliente",
    title: "Mi entrenamiento",
    sections: ["Rutina", "Mi progreso", "Plan nutricional"],
  },
];
export const destinations: Record<string, string> = {
  Panel: "/panel",
  Entrenadores: "/entrenadores",
  Clientes: "/clientes",
  Biblioteca: "/biblioteca",
  Rutina: "/mi-entrenamiento",
  "Mi progreso": "/progreso",
  "Plan nutricional": "/nutricion",
};
