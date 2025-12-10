/** @type {import('@docusaurus/plugin-content-docs').SidebarsConfig} */
const sidebars = {
  tutorialSidebar: [
    'intro',
    {
      type: 'category',
      label: 'Physical AI Fundamentals',
      items: [
        'chapter1',
        'chapter2',
        'chapter3',
        'chapter4',
        'chapter5'
      ],
    },
    {
      type: 'category',
      label: 'Implementation',
      items: [
        'implementation-overview',
      ],
    },
    {
      type: 'category',
      label: 'Tutorials',
      items: [
        'tutorial-basics/create-a-document',
        'tutorial-basics/create-a-page',
        'tutorial-basics/deploy-your-site',
      ],
    },
  ],
};

export default sidebars;
