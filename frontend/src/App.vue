<script setup>
import { ref } from 'vue'

const currentView = ref('welcome') // 'welcome', 'scan'
const urlToScan = ref('')
const scannedUrl = ref('')
const isScanning = ref(false)
const scanResult = ref(null) // null, 'safe', 'malicious'
const riskScore = ref(0)
const confidence = ref(0)
const note = ref('')
const inputError = ref('')

const startApp = () => {
  currentView.value = 'scan'
}

const performScan = async () => {
  if (!urlToScan.value) return
  
  inputError.value = ''
  if (!urlToScan.value.includes('.')) {
    inputError.value = 'Please enter a valid URL or domain (e.g. example.com)'
    return
  }

  isScanning.value = true
  scanResult.value = null
  note.value = ''
  
  try {
    const response = await fetch('http://127.0.0.1:8000/analyze', {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
      },
      body: JSON.stringify({ url: urlToScan.value })
    })

    if (!response.ok) {
      throw new Error(`API Error: ${response.status}`)
    }

    const data = await response.json()
    
    // Auto-update input to match backend's formatted URL (e.g. adding https://)
    urlToScan.value = data.url
    scannedUrl.value = data.url
    
    scanResult.value = data.is_phishing ? 'malicious' : 'safe'
    riskScore.value = data.risk_score
    confidence.value = data.confidence
    note.value = data.note || ''

  } catch (error) {
    console.error("Scan failed:", error)
    scanResult.value = null
    alert("Failed to connect to the backend scanner. Ensure the FastAPI server is running on port 8000.")
  } finally {
    isScanning.value = false
  }
}
</script>

<template>
  <!-- Main layout background -->
  <div class="min-h-screen w-full flex flex-col relative overflow-hidden text-slate-200">
    
    <!-- Decorative background elements -->
    <div class="fixed top-[-15%] left-[-10%] w-[50%] h-[50%] rounded-full bg-[#ba4242]/20 blur-[120px] pointer-events-none"></div>
    <div class="fixed bottom-[-15%] right-[-10%] w-[50%] h-[50%] rounded-full bg-emerald-600/10 blur-[120px] pointer-events-none"></div>

    <!-- Navigation Bar -->
    <header class="w-full px-8 py-5 flex items-center justify-between z-10 border-b border-slate-800/50 bg-slate-950/50 backdrop-blur-md sticky top-0">
      <div class="flex items-center gap-3 cursor-pointer" @click="currentView = 'welcome'">
        <div class="w-8 h-8 rounded-lg bg-[#ba4242] flex items-center justify-center shadow-lg shadow-[#ba4242]/30">
          <svg class="w-5 h-5 text-white" fill="none" stroke="currentColor" viewBox="0 0 24 24" xmlns="http://www.w3.org/2000/svg">
            <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2.5" d="M12 22s8-4 8-10V5l-8-3-8 3v7c0 6 8 10 8 10z"></path>
          </svg>
        </div>
        <h1 class="text-xl font-semibold tracking-tight text-white">PhishingShield</h1>
      </div>
    </header>

    <!-- Main Content Area -->
    <main class="flex-grow flex flex-col items-center justify-center p-6 z-10 relative w-full max-w-7xl mx-auto">
      
      <!-- WELCOME VIEWS -->
      <transition name="fade" mode="out-in">
        <div v-if="currentView === 'welcome'" class="max-w-3xl w-full text-center flex flex-col items-center">
          <div class="inline-flex items-center gap-2 px-3 py-1.5 rounded-full bg-[#ba4242]/10 border border-[#ba4242]/20 text-[#ba4242] text-sm font-medium mb-8">
            <span class="w-2 h-2 rounded-full bg-[#ba4242] animate-pulse"></span>
            Advanced URL Scanning Engine Active
          </div>
          <h2 class="text-5xl md:text-7xl font-bold mb-6 tracking-tight text-transparent bg-clip-text bg-gradient-to-r from-white via-[#ba4242] to-slate-400">
            Secure Your Digital <br class="hidden md:block"/> Footprint.
          </h2>
          <p class="text-lg md:text-xl text-slate-400 mb-10 max-w-2xl leading-relaxed mx-auto">
            Instantly analyze any link for malicious intent. Our advanced AI-driven scanner detects phishing attempts before they reach you.
          </p>
          <button 
            @click="startApp"
            class="group relative px-8 py-4 bg-[#ba4242] hover:bg-[#471016] text-white font-bold rounded-xl transition-all duration-300 shadow-[0_0_40px_-10px_rgba(186,66,66,0.5)] hover:shadow-[0_0_60px_-15px_rgba(186,66,66,0.7)] hover:-translate-y-0.5 flex items-center gap-3">
            Start Scanning
            <svg class="w-5 h-5 group-hover:translate-x-1 transition-transform" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M14 5l7 7m0 0l-7 7m7-7H3"></path></svg>
          </button>
        </div>

        <!-- SCAN VIEW -->
        <div v-else-if="currentView === 'scan'" class="w-full max-w-2xl">
          <div class="text-center mb-10">
            <h2 class="text-3xl font-bold text-white mb-3">Analyze a URL</h2>
            <p class="text-slate-400">Enter a suspicious link below to scan it for phishing indicators.</p>
          </div>

          <div class="bg-slate-900/40 backdrop-blur-xl border border-slate-800/80 rounded-3xl p-8 shadow-2xl">
            <form @submit.prevent="performScan" class="relative flex flex-col gap-4">
              <div class="relative">
                <div class="absolute inset-y-0 left-0 pl-4 flex items-center pointer-events-none">
                  <svg class="w-5 h-5 text-slate-500" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M13.828 10.172a4 4 0 00-5.656 0l-4 4a4 4 0 105.656 5.656l1.102-1.101m-.758-4.899a4 4 0 005.656 0l4-4a4 4 0 00-5.656-5.656l-1.1 1.1"></path></svg>
                </div>
                <input 
                  v-model="urlToScan"
                  type="text" 
                  placeholder="example.com/login"
                  required
                  class="w-full pl-12 pr-4 py-4 bg-slate-950/50 border border-slate-700/50 rounded-xl text-slate-200 placeholder-slate-500 focus:outline-none focus:ring-2 focus:ring-[#ba4242]/50 focus:border-[#ba4242] transition-all duration-300"
                  :class="{'border-rose-500/50 focus:border-rose-500 focus:ring-rose-500/50': inputError}"
                />
              </div>
              <p v-if="inputError" class="text-sm font-medium text-rose-400 mt-[-4px] mb-1 ml-1">{{ inputError }}</p>
              <button 
                type="submit" 
                :disabled="isScanning"
                class="w-full py-4 bg-[#ba4242] hover:bg-[#471016] disabled:bg-slate-800 disabled:text-slate-500 disabled:cursor-not-allowed text-white font-bold rounded-xl transition-all duration-300 shadow-lg shadow-[#ba4242]/20 flex items-center justify-center gap-3">
                <svg v-if="isScanning" class="animate-spin -ml-1 mr-3 h-5 w-5 text-white" xmlns="http://www.w3.org/2000/svg" fill="none" viewBox="0 0 24 24">
                  <circle class="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" stroke-width="4"></circle>
                  <path class="opacity-75" fill="currentColor" d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4zm2 5.291A7.962 7.962 0 014 12H0c0 3.042 1.135 5.824 3 7.938l3-2.647z"></path>
                </svg>
                {{ isScanning ? 'Analyzing...' : 'Scan URL' }}
              </button>
            </form>

            <!-- Results Section -->
            <transition name="slide-up">
              <div v-if="scanResult" class="mt-8 pt-8 border-t border-slate-800/50">
                <div v-if="scanResult === 'safe'" class="flex items-start gap-4 p-5 rounded-2xl bg-emerald-500/10 border border-emerald-500/20">
                  <div class="p-2 rounded-full bg-emerald-500/20 text-emerald-400 shrink-0">
                    <svg class="w-6 h-6" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M9 12l2 2 4-4m6 2a9 9 0 11-18 0 9 9 0 0118 0z"></path></svg>
                  </div>
                  <div class="flex-grow">
                    <h4 class="text-lg font-medium text-emerald-400 mb-1">Safe Link Detected</h4>
                    <p class="text-sm text-slate-400 leading-relaxed mb-3">We didn't find any malicious indicators for <span class="font-medium text-slate-300 break-all">{{ scannedUrl }}</span>. It appears safe to visit.</p>
                    
                    <div v-if="note" class="mt-2 mb-4 inline-flex items-start px-3 py-2 rounded-lg bg-emerald-500/10 border border-emerald-500/20 text-emerald-300 text-sm">
                      <svg class="w-4 h-4 mr-2 text-emerald-400 mt-0.5 shrink-0" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M9 12l2 2 4-4m5.618-4.016A11.955 11.955 0 0112 2.944a11.955 11.955 0 01-8.618 3.04A12.02 12.02 0 003 9c0 5.591 3.824 10.29 9 11.622 5.176-1.332 9-6.03 9-11.622 0-1.042-.133-2.052-.382-3.016z"></path></svg>
                      <span>{{ note }}</span>
                    </div>

                    <div class="flex gap-4 text-xs font-medium">
                      <div class="px-2 py-1 rounded bg-emerald-500/20 text-emerald-300 border border-emerald-500/10">Risk Score: {{ riskScore }}%</div>
                      <div class="px-2 py-1 rounded bg-slate-800 text-slate-300 border border-slate-700">Confidence: {{ confidence }}%</div>
                    </div>
                  </div>
                </div>

                <div v-if="scanResult === 'malicious'" class="flex items-start gap-4 p-5 rounded-2xl bg-rose-500/10 border border-rose-500/20">
                  <div class="p-2 mr-1 rounded-full bg-rose-500/20 text-rose-400 shrink-0">
                    <svg class="w-6 h-6" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M12 9v2m0 4h.01m-6.938 4h13.856c1.54 0 2.502-1.667 1.732-3L13.732 4c-.77-1.333-2.694-1.333-3.464 0L3.34 16c-.77 1.333.192 3 1.732 3z"></path></svg>
                  </div>
                  <div class="flex-grow">
                    <h4 class="text-lg font-medium text-rose-400 mb-1">Warning: Malicious Link</h4>
                    <p class="text-sm text-slate-400 leading-relaxed mb-3">High-confidence phishing indicators found in <span class="font-medium text-slate-300 break-all">{{ scannedUrl }}</span>. Do not provide any personal information if you visit this site.</p>
                    <div class="flex gap-4 text-xs font-medium">
                      <div class="px-2 py-1 rounded bg-rose-500/20 text-rose-300 border border-rose-500/10">Risk Score: {{ riskScore }}%</div>
                      <div class="px-2 py-1 rounded bg-slate-800 text-slate-300 border border-slate-700">Confidence: {{ confidence }}%</div>
                    </div>
                  </div>
                </div>
              </div>
            </transition>

          </div>
        </div>
      </transition>
    </main>
  </div>
</template>

<style scoped>
.fade-enter-active,
.fade-leave-active {
  transition: opacity 0.3s ease, transform 0.3s ease;
}
.fade-enter-from,
.fade-leave-to {
  opacity: 0;
  transform: scale(0.98);
}

.slide-up-enter-active,
.slide-up-leave-active {
  transition: all 0.4s cubic-bezier(0.4, 0, 0.2, 1);
}
.slide-up-enter-from,
.slide-up-leave-to {
  opacity: 0;
  transform: translateY(15px);
}
</style>
