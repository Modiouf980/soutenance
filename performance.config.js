// Configuration des Optimisations de Performance
module.exports = {
    // Configuration du Service Worker
    serviceWorker: {
        enabled: true,
        cacheName: 'sen-ecole-v1.0.0',
        staticCache: 'sen-ecole-static-v1.0.0',
        dynamicCache: 'sen-ecole-dynamic-v1.0.0',
        criticalResources: [
            '/',
            '/static/css/critical.css',
            'https://cdn.jsdelivr.net/npm/bootstrap@5.3.2/dist/css/bootstrap.min.css',
            'https://cdn.jsdelivr.net/npm/bootstrap-icons@1.11.3/font/bootstrap-icons.min.css',
            'https://fonts.googleapis.com/css2?family=Montserrat:wght@900&display=swap'
        ],
        cachePatterns: [
            /^https:\/\/cdn\.jsdelivr\.net/,
            /^https:\/\/fonts\.googleapis\.com/,
            /^https:\/\/fonts\.gstatic\.com/,
            /\.(?:css|js|woff2?|png|jpg|jpeg|svg|gif)$/
        ]
    },

    // Configuration du Virtual Scrolling
    virtualScrolling: {
        enabled: true,
        itemHeight: 250,
        threshold: 12, // Nombre minimum d'éléments pour activer le virtual scrolling
        buffer: 2 // Nombre d'éléments supplémentaires à rendre
    },

    // Configuration du Performance Monitoring
    performanceMonitoring: {
        enabled: true,
        metrics: {
            lcp: { threshold: 2500, warning: true },
            fid: { threshold: 100, warning: true },
            cls: { threshold: 0.1, warning: true },
            tti: { threshold: 3000, warning: true }
        },
        reporting: {
            enabled: true,
            endpoint: '/api/performance-metrics',
            batchSize: 10,
            interval: 5000
        }
    },

    // Configuration du Code Splitting
    codeSplitting: {
        enabled: true,
        modules: [
            {
                name: 'virtual-scroller',
                path: '/static/js/virtual-scroller.js',
                preload: true
            },
            {
                name: 'performance-monitor',
                path: '/static/js/performance-monitor.js',
                preload: true
            }
        ]
    },

    // Configuration des Animations
    animations: {
        enabled: true,
        reducedMotion: {
            enabled: true,
            mediaQuery: '(prefers-reduced-motion: reduce)'
        },
        intersectionObserver: {
            threshold: 0.1,
            rootMargin: '50px'
        },
        staggerDelay: 0.05 // Délai entre les animations des cartes
    },

    // Configuration Mobile
    mobile: {
        enabled: true,
        optimizations: {
            touchOptimization: true,
            batteryEfficiency: true,
            networkAdaptation: true,
            memoryManagement: true
        },
        breakpoints: {
            mobile: 768,
            tablet: 1024,
            desktop: 1200
        }
    },

    // Configuration du Cache
    cache: {
        strategies: {
            static: 'cache-first',
            dynamic: 'network-first',
            images: 'cache-first',
            fonts: 'cache-first'
        },
        maxAge: {
            static: 31536000, // 1 an
            dynamic: 86400,   // 1 jour
            images: 2592000,  // 30 jours
            fonts: 31536000   // 1 an
        }
    },

    // Configuration des Ressources
    resources: {
        preload: [
            'https://cdn.jsdelivr.net/npm/bootstrap@5.3.2/dist/css/bootstrap.min.css',
            'https://cdn.jsdelivr.net/npm/bootstrap-icons@1.11.3/font/bootstrap-icons.min.css',
            'https://fonts.googleapis.com/css2?family=Montserrat:wght@900&display=swap'
        ],
        preconnect: [
            'https://fonts.googleapis.com',
            'https://fonts.gstatic.com',
            'https://cdn.jsdelivr.net'
        ],
        defer: [
            'https://cdn.jsdelivr.net/npm/bootstrap@5.3.2/dist/js/bootstrap.bundle.min.js',
            'https://unpkg.com/aos@2.3.1/dist/aos.js'
        ]
    },

    // Configuration des Métriques
    metrics: {
        coreWebVitals: {
            lcp: { target: 1500, warning: 2500 },
            fid: { target: 50, warning: 100 },
            cls: { target: 0.05, warning: 0.1 }
        },
        lighthouse: {
            performance: { target: 95, warning: 90 },
            accessibility: { target: 98, warning: 95 },
            bestPractices: { target: 100, warning: 95 },
            seo: { target: 100, warning: 95 }
        }
    },

    // Configuration du Développement
    development: {
        debug: false,
        verbose: false,
        profiling: false
    },

    // Configuration de la Production
    production: {
        minification: true,
        compression: true,
        cdn: true,
        monitoring: true
    }
};
