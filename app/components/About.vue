<script setup lang="ts">
import { APP_NAME, GITHUB } from '@/core/config/env.ts'
import ChannelIcons from '@/components/channel-icons/ChannelIcons.vue'
import WeChat from '@/components/channel-icons/WeChat.vue'
</script>

<template>
  <h1 class="page-title">{{ APP_NAME }}</h1>
  <div class="about-content">
    <p class="text-xl">
      {{ $t('about_thanks') }}
    </p>
    <p>
      {{ $t('github_address') }}<a :href="GITHUB" target="_blank">{{ GITHUB }}</a>
    </p>
    <div class="about-links">
      <div class="">常见问题： <RouterLink to="/help">常见问题解答</RouterLink></div>
      <div class="flex items-center">{{ $t('about_wechat_feedback') }}<WeChat /></div>
      <div class="">
        {{ $t('about_ticket_feedback')
        }}<a :href="`https://v.wjx.cn/vm/ev0W7fv.aspx#`" target="_blank">https://v.wjx.cn/vm/ev0W7fv.aspx#</a>
      </div>
      <div class="flex items-center">
        {{ $t('about_other_channels') }}
        <ChannelIcons type="horizontal" :share="false" :wechat="false" :github="false" />
      </div>
    </div>
  </div>
</template>

<style scoped lang="scss">
.about-content {
  width: 100%;
  max-width: 40rem;
  min-width: 0;
  overflow-wrap: anywhere;
  line-height: 1.7;
}
.about-links {
  display: flex;
  flex-direction: column;
  gap: 0.9rem;
  margin-top: 2rem;
}
.about-links > div {
  flex-wrap: wrap;
  gap: 0.5rem;
}
.about-content a {
  text-decoration: underline;
  text-underline-offset: 3px;
}
</style>
