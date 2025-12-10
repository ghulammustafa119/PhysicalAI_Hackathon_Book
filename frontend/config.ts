import { Config } from '@docusaurus/types';

const config: Config = {
  title: "AI-Native Robotics & Humanoid Intelligence",
  tagline: "Developing the Future of Physical AI",
  favicon: "img/favicon.ico",

  url: "https://ghulammustafa119.github.io",
  baseUrl: "/PhysicalAI_Hackathon_Book/",

  organizationName: "ghulammustafa119",
  projectName: "PhysicalAI_Hackathon_Book",

  onBrokenLinks: "throw",
  onBrokenMarkdownLinks: "warn",

  i18n: {
    defaultLocale: "en",
    locales: ["en"],
  },

  presets: [
    [
      "classic",
      {
        docs: {
          sidebarPath: require.resolve("./sidebars.ts"),
          editUrl:
            "https://github.com/ghulammustafa119/PhysicalAI_Hackathon_Book/tree/main/",
        },
        blog: {
          showReadingTime: true,
          editUrl:
            "https://github.com/ghulammustafa119/PhysicalAI_Hackathon_Book/tree/main/",
        },
        theme: {
          customCss: require.resolve("./src/css/custom.css"),
        },
      },
    ],
  ],
};

export default config;
