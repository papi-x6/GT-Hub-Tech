import { copyFile, mkdir } from "node:fs/promises";

const outputDirectory = new URL("../static/vendor/", import.meta.url);
await mkdir(outputDirectory, { recursive: true });

const files = [
    [
        new URL("../node_modules/lucide/dist/umd/lucide.min.js", import.meta.url),
        new URL("lucide.min.js", outputDirectory),
    ],
    [
        new URL("../node_modules/lucide/LICENSE", import.meta.url),
        new URL("LUCIDE-LICENSE", outputDirectory),
    ],
    [
        new URL(
            "../node_modules/@auth0/auth0-spa-js/dist/auth0-spa-js.production.js",
            import.meta.url,
        ),
        new URL("auth0-spa-js.production.js", outputDirectory),
    ],
    [
        new URL("../node_modules/@auth0/auth0-spa-js/LICENSE", import.meta.url),
        new URL("AUTH0-LICENSE", outputDirectory),
    ],
];

await Promise.all(files.map(([source, destination]) => copyFile(source, destination)));
