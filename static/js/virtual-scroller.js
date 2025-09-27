// Virtual Scroller Module - Code Splitting
export class VirtualScroller {
    constructor(container, items, itemHeight = 200) {
        this.container = container;
        this.items = items;
        this.itemHeight = itemHeight;
        this.visibleCount = Math.ceil(window.innerHeight / itemHeight) + 2;
        this.scrollTop = 0;
        this.startIndex = 0;
        this.endIndex = Math.min(this.visibleCount, items.length);
        
        this.init();
    }
    
    init() {
        this.container.style.height = `${this.items.length * this.itemHeight}px`;
        this.container.style.position = 'relative';
        this.container.style.overflow = 'hidden';
        
        this.render();
        this.bindEvents();
    }
    
    render() {
        const fragment = document.createDocumentFragment();
        const startY = this.startIndex * this.itemHeight;
        
        for (let i = this.startIndex; i < this.endIndex; i++) {
            const item = this.items[i];
            if (item) {
                const element = this.createItemElement(item, i);
                element.style.position = 'absolute';
                element.style.top = `${startY + (i - this.startIndex) * this.itemHeight}px`;
                element.style.left = '0';
                element.style.right = '0';
                fragment.appendChild(element);
            }
        }
        
        this.container.innerHTML = '';
        this.container.appendChild(fragment);
    }
    
    createItemElement(item, index) {
        const div = document.createElement('div');
        div.innerHTML = item;
        div.className = 'virtual-item';
        div.dataset.index = index;
        return div;
    }
    
    bindEvents() {
        let ticking = false;
        const updateScroll = () => {
            const scrollTop = this.container.scrollTop;
            const newStartIndex = Math.floor(scrollTop / this.itemHeight);
            const newEndIndex = Math.min(newStartIndex + this.visibleCount, this.items.length);
            
            if (newStartIndex !== this.startIndex || newEndIndex !== this.endIndex) {
                this.startIndex = newStartIndex;
                this.endIndex = newEndIndex;
                this.render();
            }
            ticking = false;
        };
        
        this.container.addEventListener('scroll', () => {
            if (!ticking) {
                requestAnimationFrame(updateScroll);
                ticking = true;
            }
        });
    }
}

// Initialize Virtual Scrolling for large card lists
export function initVirtualScrolling() {
    const cardContainers = document.querySelectorAll('.row.g-4');
    cardContainers.forEach(container => {
        const cards = Array.from(container.children);
        if (cards.length > 12) { // Only apply virtual scrolling for large lists
            const cardHTML = cards.map(card => card.outerHTML);
            new VirtualScroller(container, cardHTML, 250);
        }
    });
}
