plugins {
    id("com.android.application")
    id("org.jetbrains.kotlin.android")
}

android {
    namespace = "com.lagback.desktoppets"
    compileSdk = 35

    defaultConfig {
        applicationId = "com.lagback.desktoppets"
        minSdk = 26
        targetSdk = 35
        versionCode = 1
        versionName = "0.1.0"
    }

    sourceSets["main"].assets.srcDirs("../pets/cat/assets")
}

kotlin {
    jvmToolchain(17)
}
