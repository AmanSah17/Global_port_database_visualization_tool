/** @type {import('tailwindcss').Config} */
module.exports = {
    content: ["./src/**/*.{html,js}"],
    theme: {
        extend: {
            colors: {
                maritime: {
                    900: '#0a192f',
                    800: '#112240',
                    700: '#233554',
                    600: '#1a3c5a',
                    100: '#e6f1ff',
                }
            }
        },
    },
    plugins: [],
}
