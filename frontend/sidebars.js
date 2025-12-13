/** @type {import('@docusaurus/plugin-content-docs').SidebarsConfig} */
const sidebars = {
  tutorialSidebar: [
    'intro',
    {
      type: 'category',
      label: 'Preface',
      items: [
        'preface',
      ],
    },
    {
      type: 'category',
      label: 'Part 1: Foundations of Physical AI',
      items: [
        'part1/intro',
        'part1/chapter1',
        'part1/chapter2',
        'part1/chapter3',
        'part1/chapter4',
        'part1/chapter5'
      ],
    },
    {
      type: 'category',
      label: 'Part 2: ROS 2 and Robotic Control',
      items: [
        'part2/overview',
        'part2/chapter6',
        'part2/chapter7',
        'part2/chapter8',
        'part2/chapter9',
        'part2/chapter10'
      ],
    },
    {
      type: 'category',
      label: 'Part 3: Advanced Applications',
      items: [
        'part3/chapter11',
        'part3/chapter12'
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
      label: 'Hardware Requirements',
      items: [
        'hardware/digital-twin',
        'hardware/edge-ai-kit',
        'hardware/robot-lab-options'
      ],
    },
  ],
};

export default sidebars;
