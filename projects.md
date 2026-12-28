---
layout: page
title: 프로젝트
permalink: /projects/
description: "공개 오픈소스 프로젝트와 기술 블로그에서 다룬 주요 시스템 설계 사례를 모았습니다."
---

공개 저장소로 배포 중인 도구와, 실제 운영·개인 워크플로우에서 설계하고 기록한 아키텍처 사례를 정리합니다.

## 오픈소스 프로젝트

<div class="project-grid">
  <div class="project-item">
    <div class="project-item-head">
      <h3 class="project-item-title">Dojang</h3>
      <div class="project-item-links">
        <a href="https://github.com/JaehaSS/dojang" target="_blank" rel="noopener noreferrer">GitHub &rarr;</a>
        <a href="{{ '/2026/12/04/dojang-multi-agent-worktree-ide/' | relative_url }}">설계 글 보기</a>
      </div>
    </div>
    <p>
      여러 AI 코딩 에이전트(Claude Code, Codex, Antigravity)를 격리된 <code>git worktree</code>에서 동시에 실행하고,
      작업 결과를 diff·hunk 단위로 검토해 승인하거나 되돌리는 로컬 데스크톱 IDE입니다.
      체크포인트 롤백, 벤더 교차 리뷰, 터미널 세션 이어받기, 프리뷰 제어 MCP 도구를 포함하며 MIT 라이선스로 공개되어 있습니다.
    </p>
    <div class="project-stack">Rust · Tauri 2 · React 19 · TypeScript · Monaco · SQLite · MCP · Git worktree</div>
  </div>

  <div class="project-item">
    <div class="project-item-head">
      <h3 class="project-item-title">forticlient-connect</h3>
      <div class="project-item-links">
        <a href="https://github.com/JaehaSS/forticlient-connect" target="_blank" rel="noopener noreferrer">GitHub &rarr;</a>
        <a href="{{ '/2025/01/19/github-action-workflow-open-source/' | relative_url }}">개발기 보기</a>
      </div>
    </div>
    <p>
      VPN 내부망에 접근해야 하는 CI/CD 파이프라인에서 FortiClient VPN 연결을 자동화하기 위해 작성하고 GitHub Marketplace에 공개한 워크플로우 액션입니다.
    </p>
    <div class="project-stack">GitHub Actions · Shell · CI/CD</div>
  </div>
</div>

## 아키텍처·시스템 설계 기록

비공개 운영 환경이나 개인 워크스페이스에서 구축한 시스템 중, 재사용할 수 있는 설계와 문제 해결 과정을 블로그 글로 정리한 사례입니다.

<div class="project-grid">
  <div class="project-item">
    <div class="project-item-head">
      <h3 class="project-item-title">개인 위키 하이브리드 검색·주입 엔진</h3>
      <div class="project-item-links">
        <a href="{{ '/2026/12/04/personal-wiki-hybrid-search-architecture/' | relative_url }}">아키텍처 글 보기 &rarr;</a>
      </div>
    </div>
    <p>
      2,500여 개의 마크다운 문서를 단일 정본으로 유지하면서 링크 그래프 컴파일러,
      <code>EmbeddingGemma 2</code> 증분 벡터 색인, SQLite FTS5 trigram + RRF 2단 하이브리드 검색으로 분리해
      AI 에이전트 세션에 예산(2–8 KB) 안에서 문맥을 주입하는 구조입니다.
    </p>
    <div class="project-stack">Markdown · Python · Rust · SQLite FTS5 · EmbeddingGemma 2 · RRF</div>
  </div>

  <div class="project-item">
    <div class="project-item-head">
      <h3 class="project-item-title">멀티테넌트 OCR 파이프라인 큐 재설계</h3>
      <div class="project-item-links">
        <a href="{{ '/2026/12/04/ocr-queue-hol-blocking-redesign/' | relative_url }}">트러블슈팅 글 보기 &rarr;</a>
      </div>
    </div>
    <p>
      여러 테넌트가 함께 쓰던 OCR 구간의 선형 지연(17.9초에서 965.3초)을 READ DB 지표로 규명하고,
      이미지 중복 디코드 축소, 테넌트별 OCR 큐·고정 슬롯 격리, DB 기반 가중치 라우팅과 무중단 컨슈머 인계로 재설계한 기록입니다.
    </p>
    <div class="project-stack">Java · Spring Boot · RabbitMQ · MariaDB · Prometheus · Grafana</div>
  </div>

  <div class="project-item">
    <div class="project-item-head">
      <h3 class="project-item-title">40만 건 대량 FCM 푸시 비동기 파이프라인</h3>
      <div class="project-item-links">
        <a href="{{ '/2025/01/19/fcm-bulk-push-performance/' | relative_url }}">성능 개선 글 보기 &rarr;</a>
      </div>
    </div>
    <p>
      Firebase Admin SDK 내부 스레드풀 과다 생성과 타임아웃 기반 메모리 누수를 진단하고,
      AWS Lambda와 <code>asyncio.Semaphore</code> 기반 비동기 병렬 호출로 전환해 40만 토큰 드라이런(전처리·Lambda 호출 포함) 처리 시간을 70분에서 4분으로 단축한 사례입니다.
    </p>
    <div class="project-stack">Python · FastAPI · AWS Lambda · FCM HTTP v1 · asyncio</div>
  </div>
</div>
