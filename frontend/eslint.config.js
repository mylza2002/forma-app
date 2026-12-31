import ts from "typescript-eslint";
export default [
  { ignores: ["src/api/schema.d.ts"] },
  ...ts.configs.recommended,
];
