const StockReviewApp = {
    proxyServer: '',
    useProxy: true,
    directApiUrl: 'https://hq.sinajs.cn/list=',
    indices: {
        sh: { code: 'sh000001', name: '上证指数' },
        sz: { code: 'sz399001', name: '深证成指' }
    },
    sectors: [
        { code: 'gn000001', name: '行业板块' },
        { code: 'gn000002', name: '概念板块' },
        { code: 'gn000003', name: '地域板块' },
        { code: 'gn000004', name: '风格板块' }
    ],

    init() {
        this.bindEvents();
        this.fetchAllData();
    },

    bindEvents() {
        document.getElementById('refresh-btn').addEventListener('click', () => {
            const refreshBtn = document.getElementById('refresh-btn');
            refreshBtn.disabled = true;
            refreshBtn.innerHTML = `
                <svg class="w-4 h-4 mr-2 animate-spin" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                    <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M4 4v5h.582m15.356 2A8.001 8.001 0 004.582 9m0 0H9m11 11v-5h-.581m0 0a8.003 8.003 0 01-15.357-2m15.357 2H15"></path>
                </svg>
                刷新中...
            `;
            
            this.fetchAllData().finally(() => {
                refreshBtn.disabled = false;
                refreshBtn.innerHTML = `
                    <svg class="w-4 h-4 mr-2" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                        <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M4 4v5h.582m15.356 2A8.001 8.001 0 004.582 9m0 0H9m11 11v-5h-.581m0 0a8.003 8.003 0 01-15.357-2m15.357 2H15"></path>
                    </svg>
                    刷新数据
                `;
            });
        });

        // 为关键点数值输入框添加事件监听器
        const keyPointValueEl = document.getElementById('key-point-value');
        if (keyPointValueEl) {
            keyPointValueEl.addEventListener('input', () => {
                // 获取当前上证指数数据
                const shCard = document.getElementById('sh-card');
                if (shCard) {
                    const shPriceEl = document.getElementById('sh-price');
                    if (shPriceEl) {
                        const shCurrent = parseFloat(shPriceEl.textContent) || 0;
                        this.updateKeyPointStatus(shCurrent);
                    }
                }
            });
        }
    },

    async fetchAllData() {
        await Promise.all([
            this.fetchStockData(),
            this.fetchSectorData(),
            this.fetchFractalData(),
            this.fetchBollData(),
            this.fetchLimitUpStocks()
        ]);
        setTimeout(() => this.calculatePosition(), 100);
    },

    async fetchFractalData() {
        try {
            const response = await fetch(`${this.proxyServer}/api/fractal`);
            
            if (!response.ok) {
                throw new Error(`HTTP error! status: ${response.status}`);
            }

            const data = await response.json();
            
            if (data.error) {
                throw new Error(data.error);
            }

            this.renderFractalData(data);
        } catch (error) {
            console.error('获取分型数据失败:', error);
        }
    },

    renderFractalData(data) {
        const fractalNameEl = document.getElementById('fractal-name');
        const fractalStatusEl = document.getElementById('fractal-status');
        
        fractalNameEl.textContent = data.name || '无分型';
        
        if (data.fractal === 'bottom') {
            fractalStatusEl.textContent = '（好）';
            fractalStatusEl.className = 'ml-2 text-red-500';
        } else if (data.fractal === 'top') {
            fractalStatusEl.textContent = '（坏）';
            fractalStatusEl.className = 'ml-2 text-green-500';
        } else {
            fractalStatusEl.textContent = '';
        }
        
        this.calculatePosition();
    },

    calculatePosition() {
        const volumeRatioStatusEl = document.getElementById('volume-ratio-status');
        const ma5ResultEl = document.getElementById('ma5-result');
        const fractalStatusEl = document.getElementById('fractal-status');
        const bollStatusEl = document.getElementById('boll-status');
        const keyPointStatusEl = document.getElementById('key-point-status');
        
        let goodCount = 0;
        
        const checkGood = (el, name) => {
            if (el) {
                const text = el.textContent.trim();
                const isGood = text === '（好）';
                return isGood;
            }
            return false;
        };
        
        if (checkGood(volumeRatioStatusEl, '资金面')) goodCount++;
        if (checkGood(ma5ResultEl, '均线')) goodCount++;
        if (checkGood(fractalStatusEl, '分型')) goodCount++;
        if (checkGood(bollStatusEl, 'BOLL')) goodCount++;
        if (checkGood(keyPointStatusEl, '关键点')) goodCount++;
        
        const positionLevels = [0, 20, 40, 60, 80, 100];
        const position = positionLevels[goodCount];
        
        const positionValueEl = document.getElementById('position-value');
        const positionBarEl = document.getElementById('position-bar');
        const positionHintEl = document.getElementById('position-hint');
        
        positionValueEl.textContent = position;
        positionBarEl.style.width = `${position}%`;
        
        let colorClass, hint;
        if (position <= 20) {
            colorClass = 'text-green-400';
            positionBarEl.className = 'h-2.5 rounded-full transition-all duration-500 bg-green-400';
            hint = '当前仓位较低，可考虑适当加仓';
        } else if (position >= 80) {
            colorClass = 'text-red-400';
            positionBarEl.className = 'h-2.5 rounded-full transition-all duration-500 bg-red-400';
            hint = '当前仓位较高，注意风险控制';
        } else {
            colorClass = 'text-yellow-400';
            positionBarEl.className = 'h-2.5 rounded-full transition-all duration-500 bg-yellow-400';
            hint = '仓位适中，保持谨慎';
        }
        
        positionValueEl.className = `text-2xl font-bold ${colorClass}`;
        positionHintEl.textContent = hint;
    },

    async fetchBollData() {
        try {
            const response = await fetch(`${this.proxyServer}/api/boll`);
            
            if (!response.ok) {
                throw new Error(`HTTP error! status: ${response.status}`);
            }

            const data = await response.json();
            
            if (data.error) {
                throw new Error(data.error);
            }

            this.renderBollData(data);
        } catch (error) {
            console.error('获取BOLL数据失败:', error);
        }
    },

    renderBollData(data) {
        const bollTextEl = document.getElementById('boll-text');
        const bollStatusEl = document.getElementById('boll-status');
        
        if (data.error) {
            bollTextEl.textContent = '数据获取失败';
            bollStatusEl.textContent = '';
            return;
        }
        
        bollTextEl.textContent = data.text || '--';
        
        if (data.status === 'good') {
            bollStatusEl.textContent = '（好）';
            bollStatusEl.className = 'ml-2 text-red-500';
        } else {
            bollStatusEl.textContent = '（坏）';
            bollStatusEl.className = 'ml-2 text-green-500';
        }
        
        this.calculatePosition();
    },

    async fetchSectorData() {
        try {
            const response = await fetch(`${this.proxyServer}/api/sector`);
            
            if (!response.ok) {
                throw new Error(`HTTP error! status: ${response.status}`);
            }

            const data = await response.json();
            
            if (data.error) {
                throw new Error(data.error);
            }

            this.renderSectorData(data);
        } catch (error) {
            console.error('获取板块数据失败:', error);
        }
    },

    renderSectorData(data) {
        const sectorSection = document.getElementById('sector-section');
        const sectorTop = document.getElementById('sector-top');
        const sectorBottom = document.getElementById('sector-bottom');
        
        if (!data.sectors || data.sectors.length === 0) {
            sectorSection.classList.add('hidden');
            return;
        }

        const topSectors = data.sectors.filter(s => s.type === 'top');
        const bottomSectors = data.sectors.filter(s => s.type === 'bottom').sort((a, b) => b.changePercent - a.changePercent);

        sectorTop.innerHTML = topSectors.map(sector => {
            return `
                <div class="flex-1 bg-red-500/10 border border-red-500/30 rounded-lg px-3 py-2 transition-all duration-300">
                    <p class="text-sm text-gray-300 truncate mb-1">${sector.name}</p>
                    <p class="text-red-500 font-bold">+${Math.abs(sector.changePercent).toFixed(2)}%</p>
                </div>
            `;
        }).join('');

        sectorBottom.innerHTML = bottomSectors.map(sector => {
            return `
                <div class="flex-1 bg-green-500/10 border border-green-500/30 rounded-lg px-3 py-2 transition-all duration-300">
                    <p class="text-sm text-gray-300 truncate mb-1">${sector.name}</p>
                    <p class="text-green-500 font-bold">-${Math.abs(sector.changePercent).toFixed(2)}%</p>
                </div>
            `;
        }).join('');

        sectorSection.classList.remove('hidden');
    },

    async fetchStockData() {
        const loadingContainer = document.getElementById('loading-container');
        const indexCards = document.getElementById('index-cards');
        const errorContainer = document.getElementById('error-container');

        loadingContainer.classList.remove('hidden');
        indexCards.classList.add('hidden');
        errorContainer.classList.add('hidden');

        try {
            if (this.useProxy) {
                await this.fetchViaProxy();
            } else {
                await this.fetchDirect();
            }
        } catch (error) {
            console.error('获取数据失败:', error);
            this.showError('无法连接市场数据，请确保代理服务器已启动（运行 python server.py）');
        } finally {
            loadingContainer.classList.add('hidden');
        }
    },

    async fetchViaProxy() {
        const response = await fetch(`${this.proxyServer}/api/stock?symbols=s_sh000001,s_sz399001`);
        
        if (!response.ok) {
            throw new Error(`HTTP error! status: ${response.status}`);
        }

        const data = await response.json();
        
        if (data.error) {
            throw new Error(data.error);
        }

        this.renderStockData(data);
    },

    async fetchDirect() {
        throw new Error('直接访问新浪财经API存在CORS限制，请使用代理服务器');
    },

    renderStockData(data) {
        const indexCards = document.getElementById('index-cards');
        indexCards.classList.remove('hidden');

        if (data.s_sh000001) {
            this.updateCard('sh', data.s_sh000001);
        }
        
        if (data.s_sz399001) {
            this.updateCard('sz', data.s_sz399001);
        }

        this.updateMarketSummary(data);

        this.updateTime();
    },

    updateMarketSummary(data) {
        const shData = data.s_sh000001;
        const szData = data.s_sz399001;
        
        if (!shData || !szData) return;

        const totalAmount = (shData.amount || 0) + (szData.amount || 0);
        
        const marketAmountEl = document.getElementById('market-amount');
        const volumeRatioStatusEl = document.getElementById('volume-ratio-status');
        const ma5StatusEl = document.getElementById('ma5-status');
        const ma5ResultEl = document.getElementById('ma5-result');

        const shVolumeRatio = shData.volumeRatio || 1;
        const szVolumeRatio = szData.volumeRatio || 1;
        const avgVolumeRatio = (shVolumeRatio + szVolumeRatio) / 2;
        
        // 计算放量/缩量
        let expandText = '';
        
        // 获取前一天的成交额（从服务器获取真实数据）
        const shYesterdayAmount = shData.yesterdayAmount || 0;
        const szYesterdayAmount = szData.yesterdayAmount || 0;
        const yesterdayAmount = shYesterdayAmount + szYesterdayAmount;
        
        if (yesterdayAmount > 0) {
            // 如果有前一天的数据，计算真实的放量/缩量
            const amountChange = totalAmount - yesterdayAmount;
            const isExpand = amountChange > 0;
            const changeStr = this.formatAmount(Math.abs(amountChange));
            expandText = isExpand ? `放量${changeStr}` : `缩量${changeStr}`;
        } else {
            // 如果没有前一天的数据，使用量比来估算
            const isExpand = avgVolumeRatio > 1;
            expandText = isExpand ? `放量` : `缩量`;
        }
        
        const amountStr = this.formatAmount(totalAmount);
        
        marketAmountEl.textContent = `${amountStr}，${expandText}，${avgVolumeRatio.toFixed(2)}`;

        const isGood = avgVolumeRatio >= 1;
        
        if (isGood) {
            volumeRatioStatusEl.textContent = '（好）';
            volumeRatioStatusEl.className = 'ml-2 text-red-500';
        } else {
            volumeRatioStatusEl.textContent = '（坏）';
            volumeRatioStatusEl.className = 'ml-2 text-green-500';
        }

        const shCurrent = shData.current;
        const shMa5 = shData.ma5 || 0;
        
        const isMa5Good = shCurrent >= shMa5 && shMa5 > 0;
        const direction = isMa5Good ? '上' : '下';
        
        ma5StatusEl.textContent = `5日线${shMa5.toFixed(2)}${direction}`;
        
        if (isMa5Good) {
            ma5ResultEl.textContent = '（好）';
            ma5ResultEl.className = 'ml-2 text-red-500';
        } else {
            ma5ResultEl.textContent = '（坏）';
            ma5ResultEl.className = 'ml-2 text-green-500';
        }

        // 更新关键点状态
        this.updateKeyPointStatus(shCurrent);
        
        this.calculatePosition();
    },

    updateKeyPointStatus(shCurrent) {
        const keyPointValueEl = document.getElementById('key-point-value');
        const keyPointDirectionEl = document.getElementById('key-point-direction');
        const keyPointStatusEl = document.getElementById('key-point-status');

        if (!keyPointValueEl || !keyPointDirectionEl || !keyPointStatusEl) return;

        const keyPointValue = parseFloat(keyPointValueEl.value) || 0;
        const isKeyPointGood = shCurrent >= keyPointValue;
        const direction = isKeyPointGood ? '上' : '下';

        keyPointDirectionEl.textContent = direction;

        if (isKeyPointGood) {
            keyPointStatusEl.textContent = '（好）';
            keyPointStatusEl.className = 'ml-2 text-red-500';
        } else {
            keyPointStatusEl.textContent = '（坏）';
            keyPointStatusEl.className = 'ml-2 text-green-500';
        }
        
        this.calculatePosition();
    },

    updateCard(prefix, stockData) {
        const { current, change, changePercent, amount, volumeRatio } = stockData;
        
        const priceEl = document.getElementById(`${prefix}-price`);
        const changePctEl = document.getElementById(`${prefix}-change-pct`);
        const amountEl = document.getElementById(`${prefix}-amount`);
        const volumeRatioEl = document.getElementById(`${prefix}-volume-ratio`);
        const cardEl = document.getElementById(`${prefix}-card`);

        priceEl.textContent = current.toFixed(2);
        
        if (amountEl && amount) {
            amountEl.textContent = this.formatAmount(amount);
        }
        
        if (volumeRatioEl && volumeRatio !== undefined) {
            volumeRatioEl.textContent = volumeRatio.toFixed(2);
        }

        const isUp = change >= 0;
        const colorClass = isUp ? 'text-red-500' : 'text-green-500';
        const glowClass = isUp ? 'card-glow-up' : 'card-glow-down';
        const arrow = isUp ? '+' : '';

        changePctEl.textContent = `${arrow}${changePercent.toFixed(2)}%`;

        priceEl.className = `text-4xl font-bold ${colorClass}`;
        changePctEl.className = `text-xl font-semibold ${colorClass}`;

        cardEl.classList.remove('card-glow-up', 'card-glow-down');
        cardEl.classList.add(glowClass);
    },

    formatAmount(amount) {
        if (amount >= 100000000) {
            return (amount / 100000000).toFixed(2) + '亿';
        } else if (amount >= 10000) {
            return (amount / 10000).toFixed(2) + '万';
        }
        return amount.toFixed(2);
    },

    updateTime() {
        const now = new Date();
        const timeStr = now.toLocaleString('zh-CN', {
            year: 'numeric',
            month: '2-digit',
            day: '2-digit',
            hour: '2-digit',
            minute: '2-digit',
            second: '2-digit'
        });
        document.getElementById('update-time').textContent = `最后更新: ${timeStr}`;
    },

    showError(message) {
        const errorContainer = document.getElementById('error-container');
        const errorMessage = document.getElementById('error-message');
        errorMessage.textContent = message;
        errorContainer.classList.remove('hidden');
    },

    async fetchLimitUpStocks() {
        try {
            const response = await fetch(`${this.proxyServer}/api/limit-up`);
            
            if (!response.ok) {
                throw new Error(`HTTP error! status: ${response.status}`);
            }

            const data = await response.json();
            
            if (data.error) {
                throw new Error(data.error);
            }

            this.renderLimitUpStocks(data);
        } catch (error) {
            console.error('获取涨停股数据失败:', error);
            this.renderLimitUpStocks({ stocks: [] });
        }
    },

    renderLimitUpStocks(data) {
        const limitUpStocksEl = document.getElementById('limit-up-stocks');
        
        if (!limitUpStocksEl) return;

        const stocks = data.stocks || [];

        if (stocks.length === 0) {
            limitUpStocksEl.innerHTML = '<p class="text-gray-400 col-span-full text-center">暂无涨停股</p>';
            return;
        }

        limitUpStocksEl.innerHTML = stocks.map(stock => {
            return `
                <div class="bg-red-500/10 border border-red-500/30 rounded-lg p-2 transition-all duration-300">
                    <p class="text-sm text-gray-300 truncate">${stock.name}</p>
                    <p class="text-red-500 font-bold text-xs">${stock.code}</p>
                </div>
            `;
        }).join('');
    }
};

window.onload = function() {
    StockReviewApp.init();
};
