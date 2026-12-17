package com.lagback.desktoppets

import android.content.Context
import android.graphics.Bitmap
import android.graphics.BitmapFactory
import android.graphics.Canvas
import android.graphics.Paint
import android.os.Handler
import android.os.Looper
import android.view.MotionEvent
import android.view.View
import android.view.WindowManager

class PetOverlayView(context: Context) : View(context) {
    private val sheet: Bitmap = context.assets.open("sheet.png").use {
        BitmapFactory.decodeStream(it)
    }
    private val paint = Paint(Paint.FILTER_BITMAP_FLAG).apply {
        isFilterBitmap = false
    }
    private val handler = Handler(Looper.getMainLooper())
    private val idleFrames = intArrayOf(0, 4)
    private var framePosition = 0
    private var dragging = false
    private var touchOffsetX = 0f
    private var touchOffsetY = 0f
    private val windowManager = context.getSystemService(Context.WINDOW_SERVICE) as WindowManager

    private val animationTick = object : Runnable {
        override fun run() {
            if (!dragging) {
                framePosition = (framePosition + 1) % idleFrames.size
                invalidate()
            }
            handler.postDelayed(this, 500L)
        }
    }

    init {
        handler.post(animationTick)
    }

    override fun onDraw(canvas: Canvas) {
        super.onDraw(canvas)
        val frame = if (dragging) 6 else idleFrames[framePosition]
        val sourceX = (frame % 4) * 32
        val sourceY = (frame / 4) * 32
        val source = android.graphics.Rect(sourceX, sourceY, sourceX + 32, sourceY + 32)
        val destination = android.graphics.Rect(0, 0, width, height)
        canvas.drawBitmap(sheet, source, destination, paint)
    }

    override fun onTouchEvent(event: MotionEvent): Boolean {
        val params = layoutParams as? WindowManager.LayoutParams ?: return false
        when (event.action) {
            MotionEvent.ACTION_DOWN -> {
                dragging = true
                touchOffsetX = event.rawX - params.x
                touchOffsetY = event.rawY - params.y
                invalidate()
                return true
            }
            MotionEvent.ACTION_MOVE -> {
                if (dragging) {
                    params.x = (event.rawX - touchOffsetX).toInt()
                    params.y = (event.rawY - touchOffsetY).toInt()
                    windowManager.updateViewLayout(this, params)
                }
                return true
            }
            MotionEvent.ACTION_UP, MotionEvent.ACTION_CANCEL -> {
                dragging = false
                invalidate()
                return true
            }
        }
        return true
    }

    fun stopAnimating() {
        handler.removeCallbacksAndMessages(null)
    }
}
