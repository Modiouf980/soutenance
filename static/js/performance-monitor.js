// Performance Monitor Module - Code Splitting
export class PerformanceMonitor {
    constructor() {
        this.metrics = {};
        this.observers = [];
        this.init();
    }
    
    init() {
        this.measureCoreWebVitals();
        this.measureCustomMetrics();
        this.setupPerformanceObserver();
    }
    
    measureCoreWebVitals() {
        // Largest Contentful Paint (LCP)
        this.measureLCP();
        
        // First Input Delay (FID)
        this.measureFID();
        
        // Cumulative Layout Shift (CLS)
        this.measureCLS();
    }
    
    measureLCP() {
        if ('PerformanceObserver' in window) {
            const observer = new PerformanceObserver((list) => {
                const entries = list.getEntries();
                const lastEntry = entries[entries.length - 1];
                this.metrics.lcp = lastEntry.startTime;
                
                if (lastEntry.startTime > 2500) {
                    console.warn('LCP exceeds threshold:', lastEntry.startTime);
                    this.reportMetric('lcp_warning', lastEntry.startTime);
                }
            });
            
            observer.observe({ entryTypes: ['largest-contentful-paint'] });
            this.observers.push(observer);
        }
    }
    
    measureFID() {
        if ('PerformanceObserver' in window) {
            const observer = new PerformanceObserver((list) => {
                const entries = list.getEntries();
                entries.forEach(entry => {
                    const fid = entry.processingStart - entry.startTime;
                    this.metrics.fid = fid;
                    
                    if (fid > 100) {
                        console.warn('FID exceeds threshold:', fid);
                        this.reportMetric('fid_warning', fid);
                    }
                });
            });
            
            observer.observe({ entryTypes: ['first-input'] });
            this.observers.push(observer);
        }
    }
    
    measureCLS() {
        if ('PerformanceObserver' in window) {
            let clsValue = 0;
            const observer = new PerformanceObserver((list) => {
                const entries = list.getEntries();
                entries.forEach(entry => {
                    if (!entry.hadRecentInput) {
                        clsValue += entry.value;
                    }
                });
                
                this.metrics.cls = clsValue;
                
                if (clsValue > 0.1) {
                    console.warn('CLS exceeds threshold:', clsValue);
                    this.reportMetric('cls_warning', clsValue);
                }
            });
            
            observer.observe({ entryTypes: ['layout-shift'] });
            this.observers.push(observer);
        }
    }
    
    measureCustomMetrics() {
        // Time to Interactive (TTI)
        this.measureTTI();
        
        // First Contentful Paint (FCP)
        this.measureFCP();
        
        // Resource timing
        this.measureResourceTiming();
    }
    
    measureTTI() {
        window.addEventListener('load', () => {
            const navigationEntry = performance.getEntriesByType('navigation')[0];
            this.metrics.ttf = navigationEntry.loadEventEnd - navigationEntry.fetchStart;
        });
    }
    
    measureFCP() {
        if ('PerformanceObserver' in window) {
            const observer = new PerformanceObserver((list) => {
                const entries = list.getEntries();
                entries.forEach(entry => {
                    this.metrics.fcp = entry.startTime;
                });
            });
            
            observer.observe({ entryTypes: ['paint'] });
            this.observers.push(observer);
        }
    }
    
    measureResourceTiming() {
        window.addEventListener('load', () => {
            const resources = performance.getEntriesByType('resource');
            const totalSize = resources.reduce((sum, resource) => {
                return sum + (resource.transferSize || 0);
            }, 0);
            
            this.metrics.totalResourceSize = totalSize;
            this.metrics.resourceCount = resources.length;
        });
    }
    
    setupPerformanceObserver() {
        // Monitor long tasks
        if ('PerformanceObserver' in window) {
            const observer = new PerformanceObserver((list) => {
                const entries = list.getEntries();
                entries.forEach(entry => {
                    if (entry.duration > 50) {
                        console.warn('Long task detected:', entry.duration);
                        this.reportMetric('long_task', entry.duration);
                    }
                });
            });
            
            observer.observe({ entryTypes: ['longtask'] });
            this.observers.push(observer);
        }
    }
    
    reportMetric(type, value) {
        // Send metrics to analytics service
        if (typeof gtag !== 'undefined') {
            gtag('event', 'performance_metric', {
                metric_type: type,
                metric_value: value,
                page_url: window.location.href
            });
        }
        
        // Send to custom analytics endpoint
        fetch('/api/performance-metrics', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify({
                type: type,
                value: value,
                url: window.location.href,
                timestamp: Date.now()
            })
        }).catch(error => {
            console.log('Failed to send performance metrics:', error);
        });
    }
    
    getMetrics() {
        return { ...this.metrics };
    }
    
    destroy() {
        this.observers.forEach(observer => observer.disconnect());
        this.observers = [];
    }
}

// Initialize performance monitoring
export function initPerformanceMonitoring() {
    return new PerformanceMonitor();
}
