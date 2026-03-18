module.exports = {
    content: [
      "./templates/**/*.html",
      "./templates/**/**/*.html",
      "./**/templates/**/*.html",      
    ],
    theme: {
      extend: {},
    },
    plugins: [require('daisyui')],
    /*
    daisyui: {
        logs: true,
        themes: ["light", "dark", "cupcake"], // o puedes definir un tema custom
      },
    darkTheme: "dark",
    */
  };