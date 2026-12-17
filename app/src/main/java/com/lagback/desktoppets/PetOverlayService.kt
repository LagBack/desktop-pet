package com.lagback.desktoppets

import android.app.Notification
import android.app.NotificationChannel
import android.app.NotificationManager
import android.app.Service
import android.content.Intent
import android.graphics.PixelFormat
import android.os.Build
import android.os.IBinder
import android.provider.Settings
import android.view.Gravity
import android.view.WindowManager

class PetOverlayService : Service() {
    private lateinit var windowManager: WindowManager
    private var petView: PetOverlayView? = null

    override fun onCreate() {
        super.onCreate()
        isRunning = true
        createNotificationChannel()
        startForeground(NOTIFICATION_ID, buildNotification())
        if (Settings.canDrawOverlays(this)) {
            showPet()
        } else {
            stopSelf()
        }
    }

    private fun showPet() {
        windowManager = getSystemService(WINDOW_SERVICE) as WindowManager
        petView = PetOverlayView(this)
        // Size the sprite in dp so it remains comfortably visible on high-density phones.
        val petSize = (32 * 4 * resources.displayMetrics.density).toInt()
        val params = WindowManager.LayoutParams(
            petSize,
            petSize,
            WindowManager.LayoutParams.TYPE_APPLICATION_OVERLAY,
            WindowManager.LayoutParams.FLAG_NOT_FOCUSABLE or
                WindowManager.LayoutParams.FLAG_LAYOUT_NO_LIMITS,
            PixelFormat.TRANSLUCENT
        ).apply {
            gravity = Gravity.TOP or Gravity.START
            x = 80
            y = 220
        }
        windowManager.addView(petView, params)
    }

    override fun onDestroy() {
        petView?.let {
            it.stopAnimating()
            if (it.isAttachedToWindow) windowManager.removeView(it)
        }
        petView = null
        isRunning = false
        super.onDestroy()
    }

    override fun onBind(intent: Intent?): IBinder? = null

    private fun createNotificationChannel() {
        if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.O) {
            val channel = NotificationChannel(
                CHANNEL_ID,
                "Zed overlay",
                NotificationManager.IMPORTANCE_LOW
            ).apply {
                description = "Keeps Zed's floating companion active."
            }
            getSystemService(NotificationManager::class.java).createNotificationChannel(channel)
        }
    }

    private fun buildNotification(): Notification {
        val builder = if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.O) {
            Notification.Builder(this, CHANNEL_ID)
        } else {
            @Suppress("DEPRECATION")
            Notification.Builder(this)
        }
        return builder
            .setContentTitle("Zed is active")
            .setContentText("Tap the app to manage your desktop pet.")
            .setSmallIcon(android.R.drawable.ic_menu_view)
            .setOngoing(true)
            .build()
    }

    companion object {
        @Volatile
        var isRunning: Boolean = false
            private set

        private const val CHANNEL_ID = "zed_overlay"
        private const val NOTIFICATION_ID = 41
    }
}
