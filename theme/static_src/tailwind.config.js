/** @type {import('tailwindcss').Config} */
module.exports = {
    content: [
        '../templates/**/*.html',
        '../../templates/**/*.html',
        '../../**/templates/**/*.html',
        '../../**/forms.py',
        '../../**/views.py',
        '../../**/components/**/*.html',
        './src/*.css',
    ],
    theme: {
        extend: {
            fontFamily: {
                sans: ['Poppins', 'ui-sans-serif', 'system-ui', 'sans-serif'],
            },
            colors: {
                primary: {
                    DEFAULT: '#38b48b',
                    50: '#effcf7',
                    100: '#d7f5e9',
                    200: '#b0ebd4',
                    300: '#77dbba',
                    400: '#46c39d',
                    500: '#38b48b',
                    600: '#238a6c',
                    700: '#1e6f58',
                    800: '#1b5848',
                    900: '#19493d',
                    950: '#0b2a22',
                },
                secondary: {
                    DEFAULT: '#455a64',
                    50: '#f4f6f7',
                    100: '#e3e8eb',
                    200: '#cad2d8',
                    300: '#a5b2bb',
                    400: '#798a95',
                    500: '#5f7079',
                    600: '#455a64',
                    700: '#3d4c53',
                    800: '#354046',
                    900: '#30393e',
                    950: '#1f2428',
                },
            },
            boxShadow: {
                card: '0 5px 15px rgba(0, 0, 0, 0.03)',
                'card-hover': '0 8px 20px rgba(0, 0, 0, 0.07)',
                button: '0 2px 4px rgba(50, 50, 93, 0.08), 0 1px 2px rgba(0, 0, 0, 0.06)',
                'button-hover': '0 4px 8px rgba(50, 50, 93, 0.08), 0 2px 4px rgba(0, 0, 0, 0.06)',
            },
            borderRadius: {
                'lg': '12px',
                'md': '8px',
                'sm': '4px',
            },
        },
    },
    corePlugins: {
        preflight: true,
    },
    plugins: [
        require('@tailwindcss/forms'),
    ],
} 