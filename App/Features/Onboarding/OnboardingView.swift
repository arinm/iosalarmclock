import SwiftUI

/// Screen 1 — value proposition + the two permission requests as SEPARATE,
/// explained steps (alarms = required, heads-up = optional benefit). One
/// combined request used to stack two system dialogs back-to-back and RootView
/// tore this screen down between them — the first-run experience read as a bug,
/// and the unexplained notifications prompt got reflex-denied, silently killing
/// the heads-up feature.
struct OnboardingView: View {
    @Environment(PermissionManager.self) private var permissions
    /// Called when the flow finishes (both steps resolved or heads-up skipped).
    var onDone: () -> Void = {}

    private enum Step { case alarms, headsUp }
    @State private var step: Step = .alarms
    @State private var requesting = false

    var body: some View {
        VStack(spacing: 28) {
            // Centered while it fits; scrolls on a small iPhone or with larger
            // text, where a plain stack cut the words off with "…". The buttons
            // stay outside, always in reach.
            ViewThatFits(in: .vertical) {
                stepContent.frame(maxHeight: .infinity)
                ScrollView { stepContent }
            }
            controls
        }
        .padding()
        .animation(.snappy, value: step == .headsUp)
    }

    @ViewBuilder
    private var stepContent: some View {
        switch step {
        case .alarms: alarmsStep
        case .headsUp: headsUpStep
        }
    }

    // MARK: Step 1 — the value pitch + the required alarm permission

    private var alarmsStep: some View {
        VStack(spacing: 28) {
            VStack(spacing: 14) {
                BrandMark(size: 76)
                Text("Skip today,\nnever forget tomorrow")
                    .font(.largeTitle.weight(.bold))
                    .multilineTextAlignment(.center)
                // NEVER name a rival mobile platform here or anywhere else in
                // the binary: App Review rejected build 12 under guideline
                // 2.3.10 over one such word in this exact line.
                Text("The smart alarm Apple's Clock should have had.")
                    .foregroundStyle(.secondary)
                    .multilineTextAlignment(.center)
            }

            VStack(alignment: .leading, spacing: 16) {
                FeatureRow(icon: "timer", title: "See the countdown",
                           detail: "Always know how long until it rings.")
                FeatureRow(icon: "bell.badge", title: "Get a heads-up",
                           detail: "A friendly nudge before the alarm goes off.")
                FeatureRow(icon: "forward.end.fill", title: "Skip just today",
                           detail: "One tap - tomorrow stays armed.")
            }
            .padding()
            .punctualCard()
        }
    }

    // MARK: Step 2 — the heads-up, explained BEFORE its system dialog

    private var headsUpStep: some View {
        VStack(spacing: 28) {
            VStack(spacing: 14) {
                Image(systemName: "bell.badge")
                    .font(.system(size: 56)).foregroundStyle(Theme.accent)
                Text("One more thing -\nthe heads-up")
                    .font(.largeTitle.weight(.bold))
                    .multilineTextAlignment(.center)
                Text("A friendly notification before each alarm, with a Skip today button right on it. This is what makes Punctual smart - and it needs notification permission.")
                    .foregroundStyle(.secondary)
                    .multilineTextAlignment(.center)
            }
            .padding()
            .punctualCard()

            VStack(alignment: .leading, spacing: 16) {
                // iOS asks about Live Activities by itself, on the Lock Screen,
                // and an app can't bring that question in here. So say it's
                // coming. Never say how to answer it (5.1.1(iv), see the buttons
                // below).
                footnote("Open Punctual in the last hour before an alarm and the countdown shows on your Lock Screen too. The first time, your iPhone asks there if you want to see it.",
                         icon: "lock.iphone")

                // The reliability warning belongs HERE, not only in Settings and
                // the Terms: this is the one screen every user passes through,
                // before they have trusted a single alarm. Someone who never
                // opens Settings should still have been told once, plainly, on
                // their way in.
                footnote("No alarm app can guarantee a ring - iOS decides. For anything you can't afford to miss, set a second alarm too.",
                         icon: "exclamationmark.shield")
            }
            .frame(maxWidth: .infinity, alignment: .leading)
        }
    }

    private func footnote(_ text: LocalizedStringKey, icon: String) -> some View {
        HStack(alignment: .firstTextBaseline, spacing: 10) {
            Image(systemName: icon).frame(width: 20)
            Text(text)
        }
        .font(.footnote)
        .foregroundStyle(.secondary)
        .accessibilityElement(children: .combine)
    }

    // MARK: Controls

    @ViewBuilder
    private var controls: some View {
        VStack(spacing: 10) {
            switch step {
            case .alarms:
                Button {
                    Task {
                        requesting = true
                        let granted = await permissions.requestAlarmKit()
                        requesting = false
                        // Advance only on grant — a denial deserves an explicit
                        // acknowledgment (note below), not a silent breeze-past.
                        if granted { step = .headsUp }
                    }
                } label: {
                    // "Continue", NOT "Allow alarms": guideline 5.1.1(iv) forbids
                    // a priming button that tells the user how to answer the
                    // system dialog that follows. Build 19 was rejected over
                    // this exact label. Explaining WHY above the button is fine
                    // and expected — only the button verb is constrained.
                    Text(requesting ? "Asking…" : "Continue")
                        .font(.headline).frame(maxWidth: .infinity).padding(.vertical, 6)
                }
                .buttonStyle(.borderedProminent)
                .disabled(requesting)

                Text("Required - this is how Punctual rings, even in silent mode.")
                    .font(.caption).foregroundStyle(.secondary)
                    .multilineTextAlignment(.center)

                if permissions.alarmKitState == .denied {
                    PermissionDeniedNote(
                        text: "Alarms can't ring until you allow this in Settings.",
                        showsSettingsLink: true
                    )
                    Button("Continue anyway") { step = .headsUp }
                        .font(.subheadline)
                        .foregroundStyle(.secondary)
                }

            case .headsUp:
                Button {
                    Task {
                        requesting = true
                        await permissions.requestNotifications()
                        requesting = false
                        onDone()
                    }
                } label: {
                    // Same rule as the alarms step above. App Review only cited
                    // that one, but this button primes a permission dialog too,
                    // so it would have been the next rejection.
                    Text(requesting ? "Asking…" : "Continue")
                        .font(.headline).frame(maxWidth: .infinity).padding(.vertical, 6)
                }
                .buttonStyle(.borderedProminent)
                .disabled(requesting)

                // Notifications are a benefit, not a requirement — always give
                // a quiet way out. The alarm itself doesn't depend on this.
                Button("Not now") { onDone() }
                    .font(.subheadline)
                    .foregroundStyle(.secondary)
            }
        }
    }
}

struct FeatureRow: View {
    let icon: String, title: LocalizedStringKey, detail: LocalizedStringKey
    var body: some View {
        HStack(spacing: 14) {
            Image(systemName: icon)
                .font(.title2).foregroundStyle(Theme.accent).frame(width: 32)
            VStack(alignment: .leading, spacing: 2) {
                Text(title).font(.headline)
                Text(detail).font(.subheadline).foregroundStyle(.secondary)
            }
            // Always as many lines as it needs, never "…".
            .fixedSize(horizontal: false, vertical: true)
            Spacer()
        }
    }
}

struct PermissionDeniedNote: View {
    let text: LocalizedStringKey
    var showsSettingsLink: Bool = false
    var body: some View {
        VStack(spacing: 6) {
            Text(text).font(.caption).foregroundStyle(.orange).multilineTextAlignment(.center)
            if showsSettingsLink, let url = URL(string: UIApplication.openSettingsURLString) {
                Link("Open Settings", destination: url).font(.caption.weight(.semibold))
            }
        }
        .padding(10)
        .background(Theme.pauseTint, in: RoundedRectangle(cornerRadius: 12, style: .continuous))
    }
}
